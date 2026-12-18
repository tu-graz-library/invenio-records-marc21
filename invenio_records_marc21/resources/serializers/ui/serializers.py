# SPDX-FileCopyrightText: 2021-2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Marc21 UI record response serializers."""

from flask_resources import BaseListSchema, JSONSerializer, MarshmallowSerializer

from .schema import Marc21UISchema


class Marc21UIJSONSerializer(MarshmallowSerializer):
    """UI JSON serializer implementation."""

    def __init__(self) -> None:
        """Marc21 UI JSON Constructor."""
        super().__init__(
            format_serializer_cls=JSONSerializer,
            object_schema_cls=Marc21UISchema,
            list_schema_cls=BaseListSchema,
        )

    def dump_obj(self, obj: dict) -> dict:
        """Dump the object using object schema class.

        Move metadata-key-value pair out of ui-key.
        """
        ret = self.object_schema.dump(obj)
        ret["metadata"] = ret["ui"].pop("metadata", None)
        return ret
