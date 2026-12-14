from pydantic import BaseModel, Field


class MenuItemCreate(BaseModel):
    name_en: str = Field(min_length=1, max_length=150)
    name_local: str | None = Field(default=None, max_length=150)
    description: str | None = None
    price_paise: int = Field(gt=0)
    category: str = Field(min_length=1, max_length=50)
    is_veg: bool = True
    is_bestseller: bool = False
    is_available: bool = True
    image_url: str | None = Field(default=None, max_length=500)


class MenuItemUpdate(BaseModel):
    # Every field is optional. Only the fields you send are changed.
    name_en: str | None = Field(default=None, min_length=1, max_length=150)
    name_local: str | None = Field(default=None, max_length=150)
    description: str | None = None
    price_paise: int | None = Field(default=None, gt=0)
    category: str | None = Field(default=None, min_length=1, max_length=50)
    is_veg: bool | None = None
    is_bestseller: bool | None = None
    is_available: bool | None = None
    image_url: str | None = Field(default=None, max_length=500)