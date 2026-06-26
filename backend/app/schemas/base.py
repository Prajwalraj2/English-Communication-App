"""
Base Schema Classes

Common base schemas for request/response models.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


# This is a base schema for all request/response models
# It is used to define the common configuration for all request/response models
# It is also used to define the common fields for all request/response models
# It is also used to define the common validation for all request/response models
# It is also used to define the common serialization for all request/response models
# It is also used to define the common deserialization for all request/response models
# It is also used to define the common validation for all request/response models
# It is also used to define the common serialization for all request/response models
# It is also used to define the common deserialization for all request/response models
class BaseSchema(BaseModel):
    """Base schema with common configuration."""

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        use_enum_values=True,
        json_encoders={
            datetime: lambda v: v.isoformat(),
        },
    )


class IDSchema(BaseSchema):
    """Schema with ID field."""

    id: int


class TimestampSchema(BaseSchema):
    """Schema with timestamp fields."""

    created_at: datetime
    updated_at: datetime


class IDTimestampSchema(IDSchema, TimestampSchema):
    """Schema with ID and timestamp fields."""

    pass
