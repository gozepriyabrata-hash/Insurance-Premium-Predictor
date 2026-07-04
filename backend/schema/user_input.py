from pydantic import BaseModel, Field, computed_field,field_validator
from typing import Literal, Annotated
from config.city_tier import tier_1_cities, tier_2_cities

class InputData(BaseModel):
    age: Annotated[int, Field(ge=0, le=120, description="Age of the individual")]
    weight: Annotated[float, Field(ge=0, le=500, description="Weight of the individual in kg")]
    height: Annotated[float, Field(ge=0, le=300, description="Height of the individual in cm")]
    income_lpa: Annotated[float, Field(ge=0, le=1000, description="Income of the individual in LPA")]
    smoker: Annotated[bool, Field(description="Whether the individual is a smoker or not")]
    city: Annotated[str, Field(description="City of the individual")]
    occupation: Annotated[Literal['retired','freelancer','student','government_job','business_owner','unemployed','private_job'], Field(description="Occupation of the individual")]


    @field_validator("city")
    @classmethod
    def normalize_city(cls, v: str) -> str:
        v = v.strip().title()
        return v

    @computed_field
    @property
    def bmi(self) -> float:
        return self.weight / ((self.height / 100) ** 2)

    @computed_field
    @property
    def lifestyle_risk(self) -> str:
        if self.smoker and self.bmi >= 30:
            return "high"
        elif self.smoker or self.bmi > 27:
            return "medium"
        else:
            return "low"

    @computed_field
    @property
    def age_group(self) -> str:
        if self.age < 25:
            return "young"
        elif self.age < 45:
            return "adult"
        elif self.age < 60:
            return "middle_aged"
        return "senior"
    
    @computed_field
    @property
    def city_tier(self) -> int:
        normalized_city = self.city.strip().title()
        if normalized_city in tier_1_cities:
            return 1
        elif normalized_city in tier_2_cities:
            return 2
        return 3
