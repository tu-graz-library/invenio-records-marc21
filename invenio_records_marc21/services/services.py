# SPDX-FileCopyrightText: 2021-2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Marc21 Record Service."""

from collections import defaultdict
from flask_principal import Identity
from invenio_db import db
from invenio_rdm_records.services import RDMRecordService
from invenio_records_resources.services.files.service import FileService
from invenio_records_resources.services.records.results import RecordItem
from invenio_records_resources.services.uow import UnitOfWork, unit_of_work

from .config import Marc21DraftFilesServiceConfig, Marc21RecordFilesServiceConfig
from .errors import EmbargoNotLiftedError
from .record import Marc21Metadata


def determine_language(text: str) -> str:
    """Determine the language - german or english - of a given text.

    Language is determined based on checking for the presence of common german or english words.
    """
    common_german_words = ["und", "der", "die", "das", "von", "aber", "für"]
    common_english_words = ["and", "the", "of", "but", "to", "for", "by"]

    count_german_words = defaultdict(int)
    count_english_words = defaultdict(int)

    n_words_required = 3

    for w in text.split():
        word = w.lower()
        if word in common_german_words:
            count_german_words[word] += 1
        if word in common_english_words:
            count_english_words[word] += 1

    if len(count_german_words) > n_words_required:
        return "ger: "
    if len(count_english_words) > n_words_required:
        return "eng: "
    return ""

class Marc21RecordService(RDMRecordService):
    """Marc21 record service class."""

    def _set_abstract_language(self, data: dict) -> dict:
        metadata = data.get("metadata", {})
        fields = metadata.get("fields", {}).get("520", [])

        for field in fields:
            if abstract := field.get("subfields",{}).get("a", ""):
                # language available?
                lang = abstract[0][0:4]
                if lang in ["ger:", "eng:"]:
                    continue
                # get language
                lang = determine_language(abstract[0])
                abstract[0] = lang + abstract[0]

        return metadata


    def _create_data(
        self,
        data: dict,
        metadata: Marc21Metadata,
        access: dict | None = None,
        *,
        files: bool = False,
    ) -> dict:
        """Create a data json.

        :param identity: Identity of user creating the record.
        :type identity: `flask_principal.identity`
        :param data: Input data according to the data schema.
        :type data: dict
        :param metadata: Input data according to the metadata schema.
        :type metadata: `services.record.Marc21Metadata`
        :param files: enable/disable file support for the record.
        :type files: bool
        :param dict access: provide access additional information
        :return: marc21 record dict
        :rtype: dict
        """
        if data is None:
            data = metadata.json
        if "files" not in data:
            data["files"] = {"enabled": files}
        if "access" not in data:
            default_access = {
                "access": {
                    "record": "public",
                    "files": "public",
                },
            }
            if access is not None:
                default_access["access"].update(access)
            data.update(default_access)

        self._set_abstract_language(data)

        return data

    @unit_of_work()
    def create(
        self,
        identity: Identity,
        data: dict | None = None,
        metadata: Marc21Metadata = Marc21Metadata(),
        files: bool = False,
        access: dict | None = None,
        uow: UnitOfWork | None = None,
    ) -> RecordItem:
        """Create a draft record.

        :param identity: Identity of user creating the record.
        :type identity: `flask_principal.identity`
        :param data: Input data according to the data schema.
        :type data: dict
        :param metadata: Input data according to the metadata schema.
        :type metadata: `services.record.Marc21Metadata`
        :param files: enable/disable file support for the record.
        :type files: bool
        :param dict access: provide access additional information
        :return: marc21 record item
        :rtype: `invenio_records_resources.services.records.results.RecordItem`
        """
        data = self._create_data(data, metadata, access, files=files)
        return super().create(identity=identity, data=data)

    @unit_of_work()
    def update_draft(
        self,
        identity,
        id_,
        data=None,
        metadata=Marc21Metadata(),
        revision_id=None,
        access=None,
        uow=None,
    ):
        """Update a draft record.

        :param identity: Identity of user creating the record.
        :type identity: `flask_principal.identity`
        :param data: Input data according to the data schema.
        :type data: dict
        :param metadata: Input data according to the metadata schema.
        :type metadata: `services.record.Marc21Metadata`
        :param files: enable/disable file support for the record.
        :type files: bool
        :param dict access: provide access additional information
        :return: marc21 record item
        :rtype: `invenio_records_resources.services.records.results.RecordItem`
        """
        data = self._create_data(data, metadata, access=access)
        return super().update_draft(
            identity=identity, id_=id_, data=data, revision_id=revision_id
        )

    def _lift_embargo_from(self, record):
        """Lifts embargo from record or draft."""
        if not record.access.lift_embargo():
            raise EmbargoNotLiftedError(record["id"])
        record.access.protection.record = "public"
        record.access.protection.files = "public"

    def _is_draft_access_field_modified(self, draft, record):
        """Returns True if draft's access field was modified."""
        return draft.get("access") == record.get("access")

    @unit_of_work()
    def lift_embargo(self, identity, _id, uow=None):
        """Lifts embargo from the record and updates draft."""
        # Get the record
        record = self.record_cls.pid.resolve(_id)

        self.require_permission(identity, "lift_embargo", record=record)

        lifted_embargo_from_draft = False
        # Check if record has already a draft
        if record.has_draft:
            draft = self.draft_cls.pid.resolve(_id, registered_only=False)

            if self._is_draft_access_field_modified(draft, record):
                # Lifts embargo from draft
                self._lift_embargo_from(draft)
                lifted_embargo_from_draft = True

        # Lifts embargo from record
        self._lift_embargo_from(record)
        # Commit and index
        record.commit()
        if record.has_draft and lifted_embargo_from_draft:
            draft.commit()
        db.session.commit()
        self.indexer.index(record)
        if record.has_draft and lifted_embargo_from_draft:
            self.indexer.index(draft)


#
# Record files
#
class Marc21RecordFilesService(FileService):
    """Marc21 record files service."""

    config_name = "MARC21_RECORDS_FILES_SERVICE_CONFIG"
    default_config = Marc21RecordFilesServiceConfig


#
# Draft files
#
class Marc21DraftFilesService(FileService):
    """Marc21 draft files service."""

    config_name = "MARC21_DRAFT_FILES_SERVICE_CONFIG"
    default_config = Marc21DraftFilesServiceConfig
