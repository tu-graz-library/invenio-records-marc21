# SPDX-FileCopyrightText: 2023-2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Marc21 Record Service facets config."""

from invenio_i18n import gettext as _
from invenio_records_resources.services.records.facets import (
    NestedTermsFacet,
    TermsFacet,
)

from ..records.fields.resourcetype import ResourceTypeEnum

is_published = TermsFacet(
    field="is_published",
    label=_("Status"),
    value_labels={"true": _("Published"), "false": _("Not published")},
)


filetype = TermsFacet(
    field="files.types",
    label=_("File type"),
    value_labels=lambda ids: {id_: id_.upper() for id_ in ids},
)


resource_type = NestedTermsFacet(
    field="metadata.fields.970.subfields.d",
    subfield="metadata.fields.970.subfields.q",
    label=_("Resource type"),
    value_labels={
        ResourceTypeEnum.HSMASTER.value: _("Masterthesis"),
        ResourceTypeEnum.HSDISS.value: _("Dissertation"),
        ResourceTypeEnum.HSHABIL.value: _("Habilitation"),
        ResourceTypeEnum.HSBACHELOR.value: _("Bachelor's thesis"),
        ResourceTypeEnum.HSDIPL: _("Diploma thesis"),
        ResourceTypeEnum.NAK: _("Archival collection"),
        ResourceTypeEnum.OAARTICLE: _("Journal article"),
        ResourceTypeEnum.OABOOKPART: _("Book chapter"),
        ResourceTypeEnum.OAMONOGRAPH: _("Book"),
    },
)

publisher = TermsFacet(
    field="metadata.fields.264.subfields.b",
    label=_("Publisher"),
)
