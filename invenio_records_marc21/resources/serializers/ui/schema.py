# SPDX-FileCopyrightText: 2021-2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Schema for marc21 ui records."""

from functools import partial

from flask_resources import BaseObjectSchema
from invenio_i18n import get_locale
from invenio_rdm_records.resources.serializers.ui.fields import AccessStatusField
from marshmallow import post_dump
from marshmallow_utils.fields import FormatDate as BaseFormatDatetime
from marshmallow_utils.fields import Function, SanitizedUnicode

from .creators import CreatorsField
from .metadata import MetadataField

FormatDatetime = partial(BaseFormatDatetime, locale=get_locale)


def record_version(obj: dict) -> str:
    """Return record's version.

    Note: version of publication from field 251 is handled in MetadataField.
    """
    return f"v{obj['versions']['index']}"


class Marc21UISchema(BaseObjectSchema):
    """Schema for dumping extra information for the UI."""

    object_key = "ui"

    id = SanitizedUnicode(data_key="id", attribute="id")

    class Meta:
        """Meta class to accept unknown fields."""

        additional = (
            "access",
            "status",
            "parent",
            "links",
            "files",
            "is_published",
        )

    access_status = AccessStatusField(attribute="access", dump_only=True)

    creators = CreatorsField(attribute="metadata", dump_only=True)

    metadata = MetadataField(attribute="metadata", dump_only=True)

    created = FormatDatetime(attribute="created", format="long")

    updated = FormatDatetime(attribute="updated", format="long")

    version = Function(record_version)

    @post_dump(pass_original=True)
    def add_links_doi(self, obj: dict, orig: dict, **_: dict) -> dict:
        """Add doi to links to be used in "invenio_app_rdm/records/macros/doi.html" for copy-button."""
        if not obj.get("links", {}).get("doi"):
            obj.setdefault("links", {})["doi"] = (
                orig.get("pids", {}).get("doi", {}).get("identifier", "unknown")
            )
        return obj
