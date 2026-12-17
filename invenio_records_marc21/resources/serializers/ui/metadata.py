# SPDX-FileCopyrightText: 2021-2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Metadata field for marc21 records."""

import re

from invenio_i18n import gettext as _
from invenio_i18n.ext import current_i18n
from marshmallow.fields import Field

from ....records.fields.resourcetype import ResourceTypeEnum
from ....services.record.metadata import Marc21Metadata


class MetadataField(Field):
    """Schema for the record metadata."""

    def _serialize(
        self,
        value: dict,
        attr: str | None,  # noqa: ARG002
        obj: dict,  # noqa: ARG002
        **__: dict,
    ) -> dict:
        """Serialise access status."""
        metadata = Marc21Metadata(json=value)

        return {
            "languages": metadata.get_values("041", subf_code="a"),
            "authors": self.get_authors(metadata),
            "titles": self.get_titles(metadata),
            "copyright": metadata.get_values("264"),
            "content": self.get_abstract(metadata),
            "description": self.get_description(metadata),
            "notes": " | ".join(metadata.get_values("500")),
            "resource_type": self.get_resource_type(metadata),
            "published": self.get_publication_date(metadata),
            "publisher": self.get_publisher(metadata),
            "license": self.get_license(metadata),
            "youtube": self.get_youtube(metadata),
            "isbn": self.get_isbn(metadata),
            "terms_of_use": self.get_terms_of_use(metadata),
            "included_in": self.get_included_in(metadata),
            "version": self.get_version_of_record(metadata),
            "version_information": self.get_version_information(metadata),
            "coordinates": metadata.get_values("255", subf_code="c"),
            "scale": metadata.get_values("255", subf_code="a"),
            "series_volume": self.get_series_volume(metadata),
            "keywords": self.get_keywords(metadata),
            "alternate_title": self.get_alternate_title(metadata),
        }

    def get_authors(self, metadata: Marc21Metadata) -> list[dict]:
        """Get authors."""
        authors = []

        _, author = metadata.get_fields("100")
        authors += [a.subfields for a in author]

        _, author = metadata.get_fields("700")
        authors += [a.subfields for a in author]

        return authors

    def get_titles(self, metadata: Marc21Metadata) -> list[str]:
        """Get title.

        The normal separator between the main title and the additional
        title is ':'.
        """
        titles = metadata.get_values("245", subf_code="a")
        additional_titles = metadata.get_values("245", subf_code="b")

        # remove alternate titles (follow "=")
        for i, add_title in enumerate(additional_titles):
            additional_titles[i] = add_title.split("=")[0]
        additional_titles = list(filter(None, additional_titles))

        if len(additional_titles) > 0:
            titles += [":"]

        titles += additional_titles

        return [re.sub(r"[<>]", "", title) for title in titles]

    def get_publication_date(self, metadata: Marc21Metadata) -> str:
        """Get publication date."""
        value = metadata.get_value("008")
        year_length = 4
        marc_008_year_start = 7
        marc_008_year_end = 11
        publication_year: str = (
            value[marc_008_year_start:marc_008_year_end] if value else ""
        )
        if len(publication_year) == year_length and publication_year.isdigit():
            return publication_year
        values = metadata.get_values("260", subf_code="c")
        if len(values) > 0:
            return "".join(values)
        values = metadata.get_values("264", subf_code="c")
        if len(values) > 0:
            return "".join(values)
        return ""

    def get_publisher(self, metadata: Marc21Metadata) -> str:
        """Get publisher."""
        values = metadata.get_values("260", subf_code="b")
        if len(values) > 0:
            return "".join(values)
        values = metadata.get_values("264", subf_code="b")
        if len(values) > 0:
            return "".join(values)
        # university publications
        university = metadata.get_value("971", ind1="5", subf_code="a")
        faculty = metadata.get_value("971", ind1="5", subf_code="b")
        institute = metadata.get_value("971", ind1="5", subf_code="c")
        value = " | ".join([university, faculty, institute])  # noqa: FLY002
        if len(value) > 0:
            return value
        return ""

    def get_license(self, metadata: Marc21Metadata) -> dict[str, str]:
        """Get license."""
        shorts = metadata.get_values("540", subf_code="f")
        urls = metadata.get_values("540", subf_code="u")

        short = shorts[0] if shorts else ""
        url = urls[0] if urls else ""
        return {"url": url, "short": short}

    def get_youtube(self, metadata: Marc21Metadata) -> str:
        """Get youtube."""
        _, fields = metadata.get_fields("856")

        if len(fields) == 0:
            return ""

        for field in fields:
            if field.get("a") == "youtube":
                return field.get("u")

        return ""

    def get_publisher_doi(self, metadata: Marc21Metadata) -> str:
        """Get youtube."""
        _, fields = metadata.get_fields("856")

        if len(fields) == 0:
            return ""

        for field in fields:
            if field.get("a") == "publisher":
                return field.get("u")

        return ""

    def get_abstract(self, metadata: Marc21Metadata) -> list[str]:
        """Get abstract(s)."""
        values = metadata.get_values("520", subf_code="a")
        # remove duplicates
        unique_abstracts = list(set(values))

        marc21_to_i18n: dict[str, str] = {
            "ger:": "de",
            "eng:": "en",
        }
        selected_language = str(current_i18n.locale)

        for abstract in unique_abstracts:
            if marc21_to_i18n.get(abstract[0:4], "") == selected_language:
                return [abstract[4:]]

        return unique_abstracts

    def get_description(self, metadata: Marc21Metadata) -> str:
        """Get descriptions."""
        _, descriptions = metadata.get_fields("300")

        out = []
        for desc in descriptions:
            out += [", ".join(val) for val in desc.subfields.values()]

        return ", ".join(out)

    def get_resource_type(self, metadata: Marc21Metadata) -> str:
        """Get resource type."""
        resource_type = metadata.get_values("970", ind1="2", subf_code="d")
        resource_types = {
            ResourceTypeEnum.HSMASTER.value: _("Masterthesis"),
            ResourceTypeEnum.HSDISS.value: _("Dissertation"),
        }

        if not resource_type:
            return ""

        return resource_types.get(resource_type[0], resource_type[0])

    def get_isbn(self, metadata: Marc21Metadata) -> str:
        """Get isbn."""
        values = metadata.get_values("020", subf_code="a")
        return (", ").join(values)

    def get_terms_of_use(self, metadata: Marc21Metadata) -> str:
        """Get terms of use."""
        return metadata.get_value("542", subf_code="f")

    def get_included_in(self, metadata: Marc21Metadata) -> str:
        """Get included in."""
        # 773 08 $$t, 773 08 $$d, 773 08 $$g
        field = metadata.get_field("773.0.8.")
        if field:
            return f"{field.get("t")}, {field.get("d")}, {field.get("g")}"
        return ""

    def get_version_of_record(self, metadata: Marc21Metadata) -> str:
        """Get version of record."""
        # 787 08 $$o
        field = metadata.get_field("787.0.8.o")
        if field:
            return f"https://doi.org/{field.get("o")}"
        return ""

    def get_version_information(self, metadata: Marc21Metadata) -> str:
        """Get version information of publication."""
        version_info_251_a = {
            "ao": "Draft Version",
            "smur": "Submitted Manuscript",
            "am": "Accepted Manuscript",
            "p": "Proof",
            "vor": "Version of Record",
            "cvor": "Corrected Version of Record",
            "evor": "Enhanced Version of Record",
        }

        value = metadata.get_value("251", subf_code="a")
        if value:
            return version_info_251_a.get(value, "Unknown Version")
        return ""

    def get_series_volume(self, metadata: Marc21Metadata) -> str:
        """Get series and volume (if present)."""
        series = metadata.get_value("490", subf_code="a")
        volume = metadata.get_value("490", subf_code="v")
        return series + ", " + volume if len(volume) > 0 else series

    def get_keywords(self, metadata: Marc21Metadata) -> list[str]:
        """Get keywords."""
        values_653 = metadata.get_values("653", subf_code="a")
        values_689 = metadata.get_values("689", subf_code="a")
        return values_653 + values_689

    def get_alternate_title(self, metadata: Marc21Metadata) -> str:
        """Get the alternate title."""
        alt_titles = metadata.get_values("246", subf_code="a")
        additional_alt_titles = metadata.get_values("246", subf_code="b")

        titles = ", ".join(alt_titles)

        if len(additional_alt_titles) > 0:
            titles += " : "

        titles += ", ".join(additional_alt_titles)

        return re.sub(r"[<>]", "", titles)
