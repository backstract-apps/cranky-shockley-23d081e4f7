from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CarbonBreakdowns(BaseModel):
    experiment_id: Optional[Union[int, float]]=None
    source_type: str
    emission_value: float
    unit: str
    created_at_dt: Optional[Any]=None


class ReadCarbonBreakdowns(BaseModel):
    experiment_id: Optional[Union[int, float]]=None
    source_type: str
    emission_value: float
    unit: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Chemicals(BaseModel):
    name: str
    hazard_category: Optional[str]=None
    eco_score: Optional[Union[int, float]]=None
    eco_alternative: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadChemicals(BaseModel):
    name: str
    hazard_category: Optional[str]=None
    eco_score: Optional[Union[int, float]]=None
    eco_alternative: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EcoSuggestions(BaseModel):
    experiment_id: Optional[Union[int, float]]=None
    suggestion_text: str
    impact_score: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadEcoSuggestions(BaseModel):
    experiment_id: Optional[Union[int, float]]=None
    suggestion_text: str
    impact_score: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ExperimentIngredients(BaseModel):
    experiment_id: Optional[Union[int, float]]=None
    chemical_id: Optional[Union[int, float]]=None
    quantity: float
    unit: str
    created_at_dt: Optional[Any]=None


class ReadExperimentIngredients(BaseModel):
    experiment_id: Optional[Union[int, float]]=None
    chemical_id: Optional[Union[int, float]]=None
    quantity: float
    unit: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Experiments(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    green_score: Optional[Union[int, float]]=None
    carbon_emissions: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadExperiments(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    green_score: Optional[Union[int, float]]=None
    carbon_emissions: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Inventory(BaseModel):
    user_id: Optional[Union[int, float]]=None
    chemical_id: Optional[Union[int, float]]=None
    quantity: float
    created_at_dt: Optional[Any]=None


class ReadInventory(BaseModel):
    user_id: Optional[Union[int, float]]=None
    chemical_id: Optional[Union[int, float]]=None
    quantity: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ScanRecords(BaseModel):
    user_id: Optional[Union[int, float]]=None
    chemical_id: Optional[Union[int, float]]=None
    image_url: str
    scan_confidence: Optional[float]=None
    scanned_at_dt: Optional[Any]=None


class ReadScanRecords(BaseModel):
    user_id: Optional[Union[int, float]]=None
    chemical_id: Optional[Union[int, float]]=None
    image_url: str
    scan_confidence: Optional[float]=None
    scanned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WastePredictions(BaseModel):
    experiment_id: Optional[Union[int, float]]=None
    predicted_waste_type: str
    neutralization_method: Optional[str]=None
    disposal_instructions: Optional[str]=None
    predicted_quantity: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadWastePredictions(BaseModel):
    experiment_id: Optional[Union[int, float]]=None
    predicted_waste_type: str
    neutralization_method: Optional[str]=None
    disposal_instructions: Optional[str]=None
    predicted_quantity: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostScanRecords(BaseModel):
    user_id: Optional[int]=None
    chemical_id: Optional[int]=None
    image_url: str = Field(..., max_length=100)
    scan_confidence: Optional[Any]=None
    scanned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCarbonBreakdowns(BaseModel):
    experiment_id: Optional[int]=None
    source_type: str = Field(..., max_length=50)
    emission_value: Any = Field(...)
    unit: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCarbonBreakdownsId(BaseModel):
    id: str = Field(..., max_length=100)
    experiment_id: Optional[int]=None
    source_type: str = Field(..., max_length=50)
    emission_value: Any = Field(...)
    unit: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWastePredictions(BaseModel):
    experiment_id: Optional[int]=None
    predicted_waste_type: str = Field(..., max_length=255)
    neutralization_method: Optional[str]=None
    disposal_instructions: Optional[str]=None
    predicted_quantity: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWastePredictionsId(BaseModel):
    id: str = Field(..., max_length=100)
    experiment_id: Optional[int]=None
    predicted_waste_type: str = Field(..., max_length=255)
    neutralization_method: Optional[str]=None
    disposal_instructions: Optional[str]=None
    predicted_quantity: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExperiments(BaseModel):
    user_id: Optional[int]=None
    name: str = Field(..., max_length=255)
    green_score: Optional[int]=None
    carbon_emissions: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExperimentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    name: str = Field(..., max_length=255)
    green_score: Optional[int]=None
    carbon_emissions: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExperimentIngredients(BaseModel):
    experiment_id: Optional[int]=None
    chemical_id: Optional[int]=None
    quantity: Any = Field(...)
    unit: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExperimentIngredientsId(BaseModel):
    id: str = Field(..., max_length=100)
    experiment_id: Optional[int]=None
    chemical_id: Optional[int]=None
    quantity: Any = Field(...)
    unit: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInventory(BaseModel):
    user_id: Optional[int]=None
    chemical_id: Optional[int]=None
    quantity: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInventoryId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    chemical_id: Optional[int]=None
    quantity: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutScanRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    chemical_id: Optional[int]=None
    image_url: str = Field(..., max_length=100)
    scan_confidence: Optional[Any]=None
    scanned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEcoSuggestions(BaseModel):
    experiment_id: Optional[int]=None
    suggestion_text: str = Field(..., max_length=100)
    impact_score: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEcoSuggestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    experiment_id: Optional[int]=None
    suggestion_text: str = Field(..., max_length=100)
    impact_score: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChemicals(BaseModel):
    name: str = Field(..., max_length=255)
    hazard_category: Optional[str]=None
    eco_score: Optional[int]=None
    eco_alternative: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChemicalsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    hazard_category: Optional[str]=None
    eco_score: Optional[int]=None
    eco_alternative: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetScanRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_scan_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCarbonBreakdownsIdQueryParams(BaseModel):
    """Query parameter validation for get_carbon_breakdowns_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCarbonBreakdownsIdQueryParams(BaseModel):
    """Query parameter validation for delete_carbon_breakdowns_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWastePredictionsIdQueryParams(BaseModel):
    """Query parameter validation for get_waste_predictions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWastePredictionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_waste_predictions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExperimentsIdQueryParams(BaseModel):
    """Query parameter validation for get_experiments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExperimentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_experiments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExperimentIngredientsIdQueryParams(BaseModel):
    """Query parameter validation for get_experiment_ingredients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExperimentIngredientsIdQueryParams(BaseModel):
    """Query parameter validation for delete_experiment_ingredients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInventoryIdQueryParams(BaseModel):
    """Query parameter validation for get_inventory_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInventoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_inventory_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteScanRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_scan_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEcoSuggestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_eco_suggestions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEcoSuggestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_eco_suggestions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChemicalsIdQueryParams(BaseModel):
    """Query parameter validation for get_chemicals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChemicalsIdQueryParams(BaseModel):
    """Query parameter validation for delete_chemicals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
