# SPDX-FileCopyrightText: 2020 CERN.
# SPDX-FileCopyrightText: 2025-2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Link store and field for generating links."""

from warnings import warn

from marshmallow import fields, missing
from uritemplate import URITemplate

from ..context import context_schema


class Links(fields.Field):
    """A links field that knows to look in the context for the schema."""

    # NOTE: forces serialization
    _CHECK_ATTRIBUTE = False

    def _serialize(self, value, attr, obj, *args, **kwargs):
        """Dump the field by using the contextual schema."""
        factory = context_schema.get().get("links_factory", None)
        namespace = context_schema.get().get("links_namespace", None)
        schema = factory.get_schema(namespace) if factory else None
        if schema:
            return schema.dump(obj, context=context_schema.get())
        else:
            return {}


def always(*args, **kwargs):
    """A function that returns True no matter what is passed to it."""
    return True


class Link(fields.Field):
    """A link field that knows how to generate a link from an object."""

    # NOTE: forces serialization
    _CHECK_ATTRIBUTE = False

    def __init__(
        self, template=None, params=None, permission=None, when=always, **kwargs
    ):
        """Constructor."""
        if isinstance(template, str):
            template = URITemplate(template)
        self.template = template
        self.permission = permission
        self.params = params
        self.when = when
        super().__init__(**kwargs)

    def _serialize(self, value, attr, obj, *args, **kwargs):
        """Dump the link by using the context."""
        factory = context_schema.get()["links_factory"]
        field_permission_check = context_schema.get().get(
            "field_permission_check", False
        )

        if field_permission_check and self.permission:
            if not field_permission_check(self.permission):
                return missing

        if not self.when(obj):
            return missing

        return factory.create_link(self.template, self.params(obj))
