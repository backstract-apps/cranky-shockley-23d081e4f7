from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_carbon_breakdowns(
    request: Request,
    db: Session,
):

    query = db.query(models.CarbonBreakdowns)

    carbon_breakdowns_all = query.all()
    carbon_breakdowns_all = (
        [new_data.to_dict() for new_data in carbon_breakdowns_all]
        if carbon_breakdowns_all
        else carbon_breakdowns_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"carbon_breakdowns_all": carbon_breakdowns_all},
    }
    return res


async def get_waste_predictions(
    request: Request,
    db: Session,
):

    query = db.query(models.WastePredictions)

    waste_predictions_all = query.all()
    waste_predictions_all = (
        [new_data.to_dict() for new_data in waste_predictions_all]
        if waste_predictions_all
        else waste_predictions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waste_predictions_all": waste_predictions_all},
    }
    return res


async def get_experiment_ingredients(
    request: Request,
    db: Session,
):

    query = db.query(models.ExperimentIngredients)

    experiment_ingredients_all = query.all()
    experiment_ingredients_all = (
        [new_data.to_dict() for new_data in experiment_ingredients_all]
        if experiment_ingredients_all
        else experiment_ingredients_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experiment_ingredients_all": experiment_ingredients_all},
    }
    return res


async def get_inventory(
    request: Request,
    db: Session,
):

    query = db.query(models.Inventory)

    inventory_all = query.all()
    inventory_all = (
        [new_data.to_dict() for new_data in inventory_all]
        if inventory_all
        else inventory_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_all": inventory_all},
    }
    return res


async def get_eco_suggestions(
    request: Request,
    db: Session,
):

    query = db.query(models.EcoSuggestions)

    eco_suggestions_all = query.all()
    eco_suggestions_all = (
        [new_data.to_dict() for new_data in eco_suggestions_all]
        if eco_suggestions_all
        else eco_suggestions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_suggestions_all": eco_suggestions_all},
    }
    return res


async def get_chemicals(
    request: Request,
    db: Session,
):

    query = db.query(models.Chemicals)

    chemicals_all = query.all()
    chemicals_all = (
        [new_data.to_dict() for new_data in chemicals_all]
        if chemicals_all
        else chemicals_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemicals_all": chemicals_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrdW1hcmlhbmFueWFyYWo3MjFAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiNGEzNjhjYzhmZDJkNDlkZTk0NWVjYWRiMzkzZWRkNzMiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiQW5hbnlhIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg0ODI0ODUyLCAiZXhwaXJ5X3RpbWUiOiAxNzg0ODI0ODUyfcsuLv6KgFzYnOqep0qiWnRMZDGOXyxImVegFujgFuhZc5Jzu62CV9cNDDlyKlCL5IgCgMPbe9qwNi-2gyxrmAw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_688cfeccf28e4f73b37d26c6968b8896",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """5cWJEEsnTkUswNxFpX27wk7h46iJ2rEOI3ZHi2iBLrQ="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """5cWJEEsnTkUswNxFpX27wk7h46iJ2rEOI3ZHi2iBLrQ="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_experiments(
    request: Request,
    db: Session,
):

    query = db.query(models.Experiments)

    experiments_all = query.all()
    experiments_all = (
        [new_data.to_dict() for new_data in experiments_all]
        if experiments_all
        else experiments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experiments_all": experiments_all},
    }
    return res


async def get_scan_records(
    request: Request,
    db: Session,
):

    query = db.query(models.ScanRecords)

    scan_records_all = query.all()
    scan_records_all = (
        [new_data.to_dict() for new_data in scan_records_all]
        if scan_records_all
        else scan_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_records_all": scan_records_all},
    }
    return res


async def get_scan_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ScanRecords)
    query = query.filter(and_(models.ScanRecords.id == id))

    scan_records_one = query.first()

    scan_records_one = (
        (
            scan_records_one.to_dict()
            if hasattr(scan_records_one, "to_dict")
            else vars(scan_records_one)
        )
        if scan_records_one
        else scan_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_records_one": scan_records_one},
    }
    return res


async def post_scan_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostScanRecords,
):
    user_id: Union[int, float] = raw_data.user_id
    chemical_id: Union[int, float] = raw_data.chemical_id
    image_url: str = raw_data.image_url
    scan_confidence: float = raw_data.scan_confidence
    scanned_at_dt: str = convert_to_datetime(raw_data.scanned_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "image_url": image_url,
        "chemical_id": chemical_id,
        "scanned_at_dt": scanned_at_dt,
        "scan_confidence": scan_confidence,
    }
    new_scan_records = models.ScanRecords(**record_to_be_added)
    db.add(new_scan_records)
    db.commit()
    db.refresh(new_scan_records)
    scan_records_inserted_record = new_scan_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_records_inserted_record": scan_records_inserted_record},
    }
    return res


async def get_carbon_breakdowns_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CarbonBreakdowns)
    query = query.filter(and_(models.CarbonBreakdowns.id == id))

    carbon_breakdowns_one = query.first()

    carbon_breakdowns_one = (
        (
            carbon_breakdowns_one.to_dict()
            if hasattr(carbon_breakdowns_one, "to_dict")
            else vars(carbon_breakdowns_one)
        )
        if carbon_breakdowns_one
        else carbon_breakdowns_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"carbon_breakdowns_one": carbon_breakdowns_one},
    }
    return res


async def post_carbon_breakdowns(
    request: Request,
    db: Session,
    raw_data: schemas.PostCarbonBreakdowns,
):
    experiment_id: Union[int, float] = raw_data.experiment_id
    source_type: str = raw_data.source_type
    emission_value: float = raw_data.emission_value
    unit: str = raw_data.unit
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "unit": unit,
        "source_type": source_type,
        "created_at_dt": created_at_dt,
        "experiment_id": experiment_id,
        "emission_value": emission_value,
    }
    new_carbon_breakdowns = models.CarbonBreakdowns(**record_to_be_added)
    db.add(new_carbon_breakdowns)
    db.commit()
    db.refresh(new_carbon_breakdowns)
    carbon_breakdowns_inserted_record = new_carbon_breakdowns.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "carbon_breakdowns_inserted_record": carbon_breakdowns_inserted_record
        },
    }
    return res


async def put_carbon_breakdowns_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCarbonBreakdownsId,
):
    id: str = raw_data.id
    experiment_id: Union[int, float] = raw_data.experiment_id
    source_type: str = raw_data.source_type
    emission_value: float = raw_data.emission_value
    unit: str = raw_data.unit
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CarbonBreakdowns)
    query = query.filter(and_(models.CarbonBreakdowns.id == id))
    carbon_breakdowns_edited_record = query.first()

    if carbon_breakdowns_edited_record:
        for key, value in {
            "id": id,
            "unit": unit,
            "source_type": source_type,
            "created_at_dt": created_at_dt,
            "experiment_id": experiment_id,
            "emission_value": emission_value,
        }.items():
            setattr(carbon_breakdowns_edited_record, key, value)

        db.commit()

        db.refresh(carbon_breakdowns_edited_record)

        carbon_breakdowns_edited_record = (
            carbon_breakdowns_edited_record.to_dict()
            if hasattr(carbon_breakdowns_edited_record, "to_dict")
            else vars(carbon_breakdowns_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"carbon_breakdowns_edited_record": carbon_breakdowns_edited_record},
    }
    return res


async def delete_carbon_breakdowns_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CarbonBreakdowns)
    query = query.filter(and_(models.CarbonBreakdowns.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        carbon_breakdowns_deleted = record_to_delete.to_dict()
    else:
        carbon_breakdowns_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"carbon_breakdowns_deleted": carbon_breakdowns_deleted},
    }
    return res


async def get_waste_predictions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WastePredictions)
    query = query.filter(and_(models.WastePredictions.id == id))

    waste_predictions_one = query.first()

    waste_predictions_one = (
        (
            waste_predictions_one.to_dict()
            if hasattr(waste_predictions_one, "to_dict")
            else vars(waste_predictions_one)
        )
        if waste_predictions_one
        else waste_predictions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waste_predictions_one": waste_predictions_one},
    }
    return res


async def post_waste_predictions(
    request: Request,
    db: Session,
    raw_data: schemas.PostWastePredictions,
):
    experiment_id: Union[int, float] = raw_data.experiment_id
    predicted_waste_type: str = raw_data.predicted_waste_type
    neutralization_method: str = raw_data.neutralization_method
    disposal_instructions: str = raw_data.disposal_instructions
    predicted_quantity: float = raw_data.predicted_quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "created_at_dt": created_at_dt,
        "experiment_id": experiment_id,
        "predicted_quantity": predicted_quantity,
        "predicted_waste_type": predicted_waste_type,
        "disposal_instructions": disposal_instructions,
        "neutralization_method": neutralization_method,
    }
    new_waste_predictions = models.WastePredictions(**record_to_be_added)
    db.add(new_waste_predictions)
    db.commit()
    db.refresh(new_waste_predictions)
    waste_predictions_inserted_record = new_waste_predictions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "waste_predictions_inserted_record": waste_predictions_inserted_record
        },
    }
    return res


async def put_waste_predictions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWastePredictionsId,
):
    id: str = raw_data.id
    experiment_id: Union[int, float] = raw_data.experiment_id
    predicted_waste_type: str = raw_data.predicted_waste_type
    neutralization_method: str = raw_data.neutralization_method
    disposal_instructions: str = raw_data.disposal_instructions
    predicted_quantity: float = raw_data.predicted_quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WastePredictions)
    query = query.filter(and_(models.WastePredictions.id == id))
    waste_predictions_edited_record = query.first()

    if waste_predictions_edited_record:
        for key, value in {
            "id": id,
            "created_at_dt": created_at_dt,
            "experiment_id": experiment_id,
            "predicted_quantity": predicted_quantity,
            "predicted_waste_type": predicted_waste_type,
            "disposal_instructions": disposal_instructions,
            "neutralization_method": neutralization_method,
        }.items():
            setattr(waste_predictions_edited_record, key, value)

        db.commit()

        db.refresh(waste_predictions_edited_record)

        waste_predictions_edited_record = (
            waste_predictions_edited_record.to_dict()
            if hasattr(waste_predictions_edited_record, "to_dict")
            else vars(waste_predictions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waste_predictions_edited_record": waste_predictions_edited_record},
    }
    return res


async def delete_waste_predictions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WastePredictions)
    query = query.filter(and_(models.WastePredictions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        waste_predictions_deleted = record_to_delete.to_dict()
    else:
        waste_predictions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waste_predictions_deleted": waste_predictions_deleted},
    }
    return res


async def get_experiments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Experiments)
    query = query.filter(and_(models.Experiments.id == id))

    experiments_one = query.first()

    experiments_one = (
        (
            experiments_one.to_dict()
            if hasattr(experiments_one, "to_dict")
            else vars(experiments_one)
        )
        if experiments_one
        else experiments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experiments_one": experiments_one},
    }
    return res


async def post_experiments(
    request: Request,
    db: Session,
    raw_data: schemas.PostExperiments,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    green_score: Union[int, float] = raw_data.green_score
    carbon_emissions: float = raw_data.carbon_emissions
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "green_score": green_score,
        "created_at_dt": created_at_dt,
        "carbon_emissions": carbon_emissions,
    }
    new_experiments = models.Experiments(**record_to_be_added)
    db.add(new_experiments)
    db.commit()
    db.refresh(new_experiments)
    experiments_inserted_record = new_experiments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experiments_inserted_record": experiments_inserted_record},
    }
    return res


async def put_experiments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExperimentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    green_score: Union[int, float] = raw_data.green_score
    carbon_emissions: float = raw_data.carbon_emissions
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Experiments)
    query = query.filter(and_(models.Experiments.id == id))
    experiments_edited_record = query.first()

    if experiments_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "green_score": green_score,
            "created_at_dt": created_at_dt,
            "carbon_emissions": carbon_emissions,
        }.items():
            setattr(experiments_edited_record, key, value)

        db.commit()

        db.refresh(experiments_edited_record)

        experiments_edited_record = (
            experiments_edited_record.to_dict()
            if hasattr(experiments_edited_record, "to_dict")
            else vars(experiments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experiments_edited_record": experiments_edited_record},
    }
    return res


async def delete_experiments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Experiments)
    query = query.filter(and_(models.Experiments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        experiments_deleted = record_to_delete.to_dict()
    else:
        experiments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experiments_deleted": experiments_deleted},
    }
    return res


async def get_experiment_ingredients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExperimentIngredients)
    query = query.filter(and_(models.ExperimentIngredients.id == id))

    experiment_ingredients_one = query.first()

    experiment_ingredients_one = (
        (
            experiment_ingredients_one.to_dict()
            if hasattr(experiment_ingredients_one, "to_dict")
            else vars(experiment_ingredients_one)
        )
        if experiment_ingredients_one
        else experiment_ingredients_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experiment_ingredients_one": experiment_ingredients_one},
    }
    return res


async def post_experiment_ingredients(
    request: Request,
    db: Session,
    raw_data: schemas.PostExperimentIngredients,
):
    experiment_id: Union[int, float] = raw_data.experiment_id
    chemical_id: Union[int, float] = raw_data.chemical_id
    quantity: float = raw_data.quantity
    unit: str = raw_data.unit
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "unit": unit,
        "quantity": quantity,
        "chemical_id": chemical_id,
        "created_at_dt": created_at_dt,
        "experiment_id": experiment_id,
    }
    new_experiment_ingredients = models.ExperimentIngredients(**record_to_be_added)
    db.add(new_experiment_ingredients)
    db.commit()
    db.refresh(new_experiment_ingredients)
    experiment_ingredients_inserted_record = new_experiment_ingredients.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "experiment_ingredients_inserted_record": experiment_ingredients_inserted_record
        },
    }
    return res


async def put_experiment_ingredients_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExperimentIngredientsId,
):
    id: str = raw_data.id
    experiment_id: Union[int, float] = raw_data.experiment_id
    chemical_id: Union[int, float] = raw_data.chemical_id
    quantity: float = raw_data.quantity
    unit: str = raw_data.unit
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ExperimentIngredients)
    query = query.filter(and_(models.ExperimentIngredients.id == id))
    experiment_ingredients_edited_record = query.first()

    if experiment_ingredients_edited_record:
        for key, value in {
            "id": id,
            "unit": unit,
            "quantity": quantity,
            "chemical_id": chemical_id,
            "created_at_dt": created_at_dt,
            "experiment_id": experiment_id,
        }.items():
            setattr(experiment_ingredients_edited_record, key, value)

        db.commit()

        db.refresh(experiment_ingredients_edited_record)

        experiment_ingredients_edited_record = (
            experiment_ingredients_edited_record.to_dict()
            if hasattr(experiment_ingredients_edited_record, "to_dict")
            else vars(experiment_ingredients_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "experiment_ingredients_edited_record": experiment_ingredients_edited_record
        },
    }
    return res


async def delete_experiment_ingredients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExperimentIngredients)
    query = query.filter(and_(models.ExperimentIngredients.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        experiment_ingredients_deleted = record_to_delete.to_dict()
    else:
        experiment_ingredients_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"experiment_ingredients_deleted": experiment_ingredients_deleted},
    }
    return res


async def get_inventory_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Inventory)
    query = query.filter(and_(models.Inventory.id == id))

    inventory_one = query.first()

    inventory_one = (
        (
            inventory_one.to_dict()
            if hasattr(inventory_one, "to_dict")
            else vars(inventory_one)
        )
        if inventory_one
        else inventory_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_one": inventory_one},
    }
    return res


async def post_inventory(
    request: Request,
    db: Session,
    raw_data: schemas.PostInventory,
):
    user_id: Union[int, float] = raw_data.user_id
    chemical_id: Union[int, float] = raw_data.chemical_id
    quantity: float = raw_data.quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "quantity": quantity,
        "chemical_id": chemical_id,
        "created_at_dt": created_at_dt,
    }
    new_inventory = models.Inventory(**record_to_be_added)
    db.add(new_inventory)
    db.commit()
    db.refresh(new_inventory)
    inventory_inserted_record = new_inventory.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_inserted_record": inventory_inserted_record},
    }
    return res


async def put_inventory_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInventoryId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    chemical_id: Union[int, float] = raw_data.chemical_id
    quantity: float = raw_data.quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Inventory)
    query = query.filter(and_(models.Inventory.id == id))
    inventory_edited_record = query.first()

    if inventory_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "quantity": quantity,
            "chemical_id": chemical_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(inventory_edited_record, key, value)

        db.commit()

        db.refresh(inventory_edited_record)

        inventory_edited_record = (
            inventory_edited_record.to_dict()
            if hasattr(inventory_edited_record, "to_dict")
            else vars(inventory_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_edited_record": inventory_edited_record},
    }
    return res


async def delete_inventory_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Inventory)
    query = query.filter(and_(models.Inventory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        inventory_deleted = record_to_delete.to_dict()
    else:
        inventory_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_deleted": inventory_deleted},
    }
    return res


async def put_scan_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutScanRecordsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    chemical_id: Union[int, float] = raw_data.chemical_id
    image_url: str = raw_data.image_url
    scan_confidence: float = raw_data.scan_confidence
    scanned_at_dt: str = convert_to_datetime(raw_data.scanned_at_dt)

    query = db.query(models.ScanRecords)
    query = query.filter(and_(models.ScanRecords.id == id))
    scan_records_edited_record = query.first()

    if scan_records_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "image_url": image_url,
            "chemical_id": chemical_id,
            "scanned_at_dt": scanned_at_dt,
            "scan_confidence": scan_confidence,
        }.items():
            setattr(scan_records_edited_record, key, value)

        db.commit()

        db.refresh(scan_records_edited_record)

        scan_records_edited_record = (
            scan_records_edited_record.to_dict()
            if hasattr(scan_records_edited_record, "to_dict")
            else vars(scan_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_records_edited_record": scan_records_edited_record},
    }
    return res


async def delete_scan_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ScanRecords)
    query = query.filter(and_(models.ScanRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scan_records_deleted = record_to_delete.to_dict()
    else:
        scan_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scan_records_deleted": scan_records_deleted},
    }
    return res


async def get_eco_suggestions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcoSuggestions)
    query = query.filter(and_(models.EcoSuggestions.id == id))

    eco_suggestions_one = query.first()

    eco_suggestions_one = (
        (
            eco_suggestions_one.to_dict()
            if hasattr(eco_suggestions_one, "to_dict")
            else vars(eco_suggestions_one)
        )
        if eco_suggestions_one
        else eco_suggestions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_suggestions_one": eco_suggestions_one},
    }
    return res


async def post_eco_suggestions(
    request: Request,
    db: Session,
    raw_data: schemas.PostEcoSuggestions,
):
    experiment_id: Union[int, float] = raw_data.experiment_id
    suggestion_text: str = raw_data.suggestion_text
    impact_score: Union[int, float] = raw_data.impact_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "impact_score": impact_score,
        "created_at_dt": created_at_dt,
        "experiment_id": experiment_id,
        "suggestion_text": suggestion_text,
    }
    new_eco_suggestions = models.EcoSuggestions(**record_to_be_added)
    db.add(new_eco_suggestions)
    db.commit()
    db.refresh(new_eco_suggestions)
    eco_suggestions_inserted_record = new_eco_suggestions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_suggestions_inserted_record": eco_suggestions_inserted_record},
    }
    return res


async def put_eco_suggestions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEcoSuggestionsId,
):
    id: str = raw_data.id
    experiment_id: Union[int, float] = raw_data.experiment_id
    suggestion_text: str = raw_data.suggestion_text
    impact_score: Union[int, float] = raw_data.impact_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.EcoSuggestions)
    query = query.filter(and_(models.EcoSuggestions.id == id))
    eco_suggestions_edited_record = query.first()

    if eco_suggestions_edited_record:
        for key, value in {
            "id": id,
            "impact_score": impact_score,
            "created_at_dt": created_at_dt,
            "experiment_id": experiment_id,
            "suggestion_text": suggestion_text,
        }.items():
            setattr(eco_suggestions_edited_record, key, value)

        db.commit()

        db.refresh(eco_suggestions_edited_record)

        eco_suggestions_edited_record = (
            eco_suggestions_edited_record.to_dict()
            if hasattr(eco_suggestions_edited_record, "to_dict")
            else vars(eco_suggestions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_suggestions_edited_record": eco_suggestions_edited_record},
    }
    return res


async def delete_eco_suggestions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EcoSuggestions)
    query = query.filter(and_(models.EcoSuggestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        eco_suggestions_deleted = record_to_delete.to_dict()
    else:
        eco_suggestions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"eco_suggestions_deleted": eco_suggestions_deleted},
    }
    return res


async def get_chemicals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Chemicals)
    query = query.filter(and_(models.Chemicals.id == id))

    chemicals_one = query.first()

    chemicals_one = (
        (
            chemicals_one.to_dict()
            if hasattr(chemicals_one, "to_dict")
            else vars(chemicals_one)
        )
        if chemicals_one
        else chemicals_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemicals_one": chemicals_one},
    }
    return res


async def post_chemicals(
    request: Request,
    db: Session,
    raw_data: schemas.PostChemicals,
):
    name: str = raw_data.name
    hazard_category: str = raw_data.hazard_category
    eco_score: Union[int, float] = raw_data.eco_score
    eco_alternative: str = raw_data.eco_alternative
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "eco_score": eco_score,
        "created_at_dt": created_at_dt,
        "eco_alternative": eco_alternative,
        "hazard_category": hazard_category,
    }
    new_chemicals = models.Chemicals(**record_to_be_added)
    db.add(new_chemicals)
    db.commit()
    db.refresh(new_chemicals)
    chemicals_inserted_record = new_chemicals.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemicals_inserted_record": chemicals_inserted_record},
    }
    return res


async def put_chemicals_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChemicalsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    hazard_category: str = raw_data.hazard_category
    eco_score: Union[int, float] = raw_data.eco_score
    eco_alternative: str = raw_data.eco_alternative
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Chemicals)
    query = query.filter(and_(models.Chemicals.id == id))
    chemicals_edited_record = query.first()

    if chemicals_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "eco_score": eco_score,
            "created_at_dt": created_at_dt,
            "eco_alternative": eco_alternative,
            "hazard_category": hazard_category,
        }.items():
            setattr(chemicals_edited_record, key, value)

        db.commit()

        db.refresh(chemicals_edited_record)

        chemicals_edited_record = (
            chemicals_edited_record.to_dict()
            if hasattr(chemicals_edited_record, "to_dict")
            else vars(chemicals_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemicals_edited_record": chemicals_edited_record},
    }
    return res


async def delete_chemicals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Chemicals)
    query = query.filter(and_(models.Chemicals.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chemicals_deleted = record_to_delete.to_dict()
    else:
        chemicals_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemicals_deleted": chemicals_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """5cWJEEsnTkUswNxFpX27wk7h46iJ2rEOI3ZHi2iBLrQ=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
