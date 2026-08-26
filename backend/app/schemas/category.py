from pydantic import BaseModel, Field, field_validator


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    kind: str
    color: str = Field(pattern=r"^#[0-9A-Fa-f]{6}$")

    @field_validator("kind")
    @classmethod
    def validate_kind(cls, v: str) -> str:
        if v not in ("income", "expense"):
            raise ValueError("kind yalnızca 'income' veya 'expense' olabilir")
        return v


class CategoryResponse(BaseModel):
    id: int
    slug: str
    name: str
    kind: str
    color: str
    default_color: str
    is_custom: bool

    model_config = {"from_attributes": True}


class CategoryColorUpdate(BaseModel):
    color: str = Field(pattern=r"^#[0-9A-Fa-f]{6}$")
