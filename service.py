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


async def get_leaderboard_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaderboardEntries)

    leaderboard_entries_all = query.all()
    leaderboard_entries_all = (
        [new_data.to_dict() for new_data in leaderboard_entries_all]
        if leaderboard_entries_all
        else leaderboard_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_all": leaderboard_entries_all},
    }
    return res


async def get_achievement_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.AchievementBadges)

    achievement_badges_all = query.all()
    achievement_badges_all = (
        [new_data.to_dict() for new_data in achievement_badges_all]
        if achievement_badges_all
        else achievement_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievement_badges_all": achievement_badges_all},
    }
    return res


async def get_achievement_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AchievementBadges)
    query = query.filter(and_(models.AchievementBadges.id == id))

    achievement_badges_one = query.first()

    achievement_badges_one = (
        (
            achievement_badges_one.to_dict()
            if hasattr(achievement_badges_one, "to_dict")
            else vars(achievement_badges_one)
        )
        if achievement_badges_one
        else achievement_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievement_badges_one": achievement_badges_one},
    }
    return res


async def get_daily_missions(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyMissions)

    daily_missions_all = query.all()
    daily_missions_all = (
        [new_data.to_dict() for new_data in daily_missions_all]
        if daily_missions_all
        else daily_missions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_missions_all": daily_missions_all},
    }
    return res


async def get_daily_missions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyMissions)
    query = query.filter(and_(models.DailyMissions.id == id))

    daily_missions_one = query.first()

    daily_missions_one = (
        (
            daily_missions_one.to_dict()
            if hasattr(daily_missions_one, "to_dict")
            else vars(daily_missions_one)
        )
        if daily_missions_one
        else daily_missions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_missions_one": daily_missions_one},
    }
    return res


async def post_daily_missions(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyMissions,
):
    title: str = raw_data.title
    description: str = raw_data.description
    mission_type: str = raw_data.mission_type
    target_value: Union[int, float] = raw_data.target_value
    reward_coins: Union[int, float] = raw_data.reward_coins
    reward_xp: Union[int, float] = raw_data.reward_xp
    is_active: Union[int, float] = raw_data.is_active
    valid_date: str = convert_to_datetime(raw_data.valid_date)

    record_to_be_added = {
        "title": title,
        "is_active": is_active,
        "reward_xp": reward_xp,
        "valid_date": valid_date,
        "description": description,
        "mission_type": mission_type,
        "reward_coins": reward_coins,
        "target_value": target_value,
    }
    new_daily_missions = models.DailyMissions(**record_to_be_added)
    db.add(new_daily_missions)
    db.commit()
    db.refresh(new_daily_missions)
    daily_missions_inserted_record = new_daily_missions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_missions_inserted_record": daily_missions_inserted_record},
    }
    return res


async def put_daily_missions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyMissionsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    mission_type: str = raw_data.mission_type
    target_value: Union[int, float] = raw_data.target_value
    reward_coins: Union[int, float] = raw_data.reward_coins
    reward_xp: Union[int, float] = raw_data.reward_xp
    is_active: Union[int, float] = raw_data.is_active
    valid_date: str = convert_to_datetime(raw_data.valid_date)

    query = db.query(models.DailyMissions)
    query = query.filter(and_(models.DailyMissions.id == id))
    daily_missions_edited_record = query.first()

    if daily_missions_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "is_active": is_active,
            "reward_xp": reward_xp,
            "valid_date": valid_date,
            "description": description,
            "mission_type": mission_type,
            "reward_coins": reward_coins,
            "target_value": target_value,
        }.items():
            setattr(daily_missions_edited_record, key, value)

        db.commit()

        db.refresh(daily_missions_edited_record)

        daily_missions_edited_record = (
            daily_missions_edited_record.to_dict()
            if hasattr(daily_missions_edited_record, "to_dict")
            else vars(daily_missions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_missions_edited_record": daily_missions_edited_record},
    }
    return res


async def get_characters(
    request: Request,
    db: Session,
):

    query = db.query(models.Characters)

    characters_all = query.all()
    characters_all = (
        [new_data.to_dict() for new_data in characters_all]
        if characters_all
        else characters_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_all": characters_all},
    }
    return res


async def get_companion_pets(
    request: Request,
    db: Session,
):

    query = db.query(models.CompanionPets)

    companion_pets_all = query.all()
    companion_pets_all = (
        [new_data.to_dict() for new_data in companion_pets_all]
        if companion_pets_all
        else companion_pets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companion_pets_all": companion_pets_all},
    }
    return res


async def get_companion_pets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanionPets)
    query = query.filter(and_(models.CompanionPets.id == id))

    companion_pets_one = query.first()

    companion_pets_one = (
        (
            companion_pets_one.to_dict()
            if hasattr(companion_pets_one, "to_dict")
            else vars(companion_pets_one)
        )
        if companion_pets_one
        else companion_pets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companion_pets_one": companion_pets_one},
    }
    return res


async def post_companion_pets(
    request: Request,
    db: Session,
    raw_data: schemas.PostCompanionPets,
):
    pet_name: str = raw_data.pet_name
    description: str = raw_data.description
    passive_bonus: str = raw_data.passive_bonus
    cost_coins: Union[int, float] = raw_data.cost_coins
    cost_gems: Union[int, float] = raw_data.cost_gems
    rarity_tier: str = raw_data.rarity_tier
    preview_url: str = raw_data.preview_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "pet_name": pet_name,
        "cost_gems": cost_gems,
        "is_active": is_active,
        "cost_coins": cost_coins,
        "description": description,
        "preview_url": preview_url,
        "rarity_tier": rarity_tier,
        "created_at_dt": created_at_dt,
        "passive_bonus": passive_bonus,
    }
    new_companion_pets = models.CompanionPets(**record_to_be_added)
    db.add(new_companion_pets)
    db.commit()
    db.refresh(new_companion_pets)
    companion_pets_inserted_record = new_companion_pets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companion_pets_inserted_record": companion_pets_inserted_record},
    }
    return res


async def get_player_skins(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerSkins)

    player_skins_all = query.all()
    player_skins_all = (
        [new_data.to_dict() for new_data in player_skins_all]
        if player_skins_all
        else player_skins_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_skins_all": player_skins_all},
    }
    return res


async def get_player_skins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerSkins)
    query = query.filter(and_(models.PlayerSkins.id == id))

    player_skins_one = query.first()

    player_skins_one = (
        (
            player_skins_one.to_dict()
            if hasattr(player_skins_one, "to_dict")
            else vars(player_skins_one)
        )
        if player_skins_one
        else player_skins_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_skins_one": player_skins_one},
    }
    return res


async def post_player_skins(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerSkins,
):
    player_id: Union[int, float] = raw_data.player_id
    skin_id: Union[int, float] = raw_data.skin_id
    is_equipped: Union[int, float] = raw_data.is_equipped
    acquired_at_dt: str = convert_to_datetime(raw_data.acquired_at_dt)

    record_to_be_added = {
        "skin_id": skin_id,
        "player_id": player_id,
        "is_equipped": is_equipped,
        "acquired_at_dt": acquired_at_dt,
    }
    new_player_skins = models.PlayerSkins(**record_to_be_added)
    db.add(new_player_skins)
    db.commit()
    db.refresh(new_player_skins)
    player_skins_inserted_record = new_player_skins.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_skins_inserted_record": player_skins_inserted_record},
    }
    return res


async def get_player_characters(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerCharacters)

    player_characters_all = query.all()
    player_characters_all = (
        [new_data.to_dict() for new_data in player_characters_all]
        if player_characters_all
        else player_characters_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_characters_all": player_characters_all},
    }
    return res


async def get_player_characters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerCharacters)
    query = query.filter(and_(models.PlayerCharacters.id == id))

    player_characters_one = query.first()

    player_characters_one = (
        (
            player_characters_one.to_dict()
            if hasattr(player_characters_one, "to_dict")
            else vars(player_characters_one)
        )
        if player_characters_one
        else player_characters_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_characters_one": player_characters_one},
    }
    return res


async def post_player_characters(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerCharacters,
):
    player_id: Union[int, float] = raw_data.player_id
    character_id: Union[int, float] = raw_data.character_id
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    is_selected: Union[int, float] = raw_data.is_selected
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "player_id": player_id,
        "is_selected": is_selected,
        "is_unlocked": is_unlocked,
        "character_id": character_id,
        "created_at_dt": created_at_dt,
    }
    new_player_characters = models.PlayerCharacters(**record_to_be_added)
    db.add(new_player_characters)
    db.commit()
    db.refresh(new_player_characters)
    player_characters_inserted_record = new_player_characters.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_characters_inserted_record": player_characters_inserted_record
        },
    }
    return res


async def put_player_characters_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerCharactersId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    character_id: Union[int, float] = raw_data.character_id
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    is_selected: Union[int, float] = raw_data.is_selected
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PlayerCharacters)
    query = query.filter(and_(models.PlayerCharacters.id == id))
    player_characters_edited_record = query.first()

    if player_characters_edited_record:
        for key, value in {
            "id": id,
            "player_id": player_id,
            "is_selected": is_selected,
            "is_unlocked": is_unlocked,
            "character_id": character_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(player_characters_edited_record, key, value)

        db.commit()

        db.refresh(player_characters_edited_record)

        player_characters_edited_record = (
            player_characters_edited_record.to_dict()
            if hasattr(player_characters_edited_record, "to_dict")
            else vars(player_characters_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_characters_edited_record": player_characters_edited_record},
    }
    return res


async def delete_player_characters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerCharacters)
    query = query.filter(and_(models.PlayerCharacters.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_characters_deleted = record_to_delete.to_dict()
    else:
        player_characters_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_characters_deleted": player_characters_deleted},
    }
    return res


async def get_admin_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AdminAuditLogs)

    admin_audit_logs_all = query.all()
    admin_audit_logs_all = (
        [new_data.to_dict() for new_data in admin_audit_logs_all]
        if admin_audit_logs_all
        else admin_audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_all": admin_audit_logs_all},
    }
    return res


async def get_admin_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminAuditLogs)
    query = query.filter(and_(models.AdminAuditLogs.id == id))

    admin_audit_logs_one = query.first()

    admin_audit_logs_one = (
        (
            admin_audit_logs_one.to_dict()
            if hasattr(admin_audit_logs_one, "to_dict")
            else vars(admin_audit_logs_one)
        )
        if admin_audit_logs_one
        else admin_audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_one": admin_audit_logs_one},
    }
    return res


async def post_admin_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdminAuditLogs,
):
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    action_type: str = raw_data.action_type
    target_entity: str = raw_data.target_entity
    target_entity_id: Union[int, float] = raw_data.target_entity_id
    action_detail: str = raw_data.action_detail
    performed_at_dt: str = convert_to_datetime(raw_data.performed_at_dt)

    record_to_be_added = {
        "action_type": action_type,
        "action_detail": action_detail,
        "admin_user_id": admin_user_id,
        "target_entity": target_entity,
        "performed_at_dt": performed_at_dt,
        "target_entity_id": target_entity_id,
    }
    new_admin_audit_logs = models.AdminAuditLogs(**record_to_be_added)
    db.add(new_admin_audit_logs)
    db.commit()
    db.refresh(new_admin_audit_logs)
    admin_audit_logs_inserted_record = new_admin_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_inserted_record": admin_audit_logs_inserted_record},
    }
    return res


async def put_admin_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdminAuditLogsId,
):
    id: str = raw_data.id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    action_type: str = raw_data.action_type
    target_entity: str = raw_data.target_entity
    target_entity_id: Union[int, float] = raw_data.target_entity_id
    action_detail: str = raw_data.action_detail
    performed_at_dt: str = convert_to_datetime(raw_data.performed_at_dt)

    query = db.query(models.AdminAuditLogs)
    query = query.filter(and_(models.AdminAuditLogs.id == id))
    admin_audit_logs_edited_record = query.first()

    if admin_audit_logs_edited_record:
        for key, value in {
            "id": id,
            "action_type": action_type,
            "action_detail": action_detail,
            "admin_user_id": admin_user_id,
            "target_entity": target_entity,
            "performed_at_dt": performed_at_dt,
            "target_entity_id": target_entity_id,
        }.items():
            setattr(admin_audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(admin_audit_logs_edited_record)

        admin_audit_logs_edited_record = (
            admin_audit_logs_edited_record.to_dict()
            if hasattr(admin_audit_logs_edited_record, "to_dict")
            else vars(admin_audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_edited_record": admin_audit_logs_edited_record},
    }
    return res


async def delete_admin_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminAuditLogs)
    query = query.filter(and_(models.AdminAuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        admin_audit_logs_deleted = record_to_delete.to_dict()
    else:
        admin_audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_deleted": admin_audit_logs_deleted},
    }
    return res


async def get_player_power_ups(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerPowerUps)

    player_power_ups_all = query.all()
    player_power_ups_all = (
        [new_data.to_dict() for new_data in player_power_ups_all]
        if player_power_ups_all
        else player_power_ups_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_power_ups_all": player_power_ups_all},
    }
    return res


async def get_player_power_ups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerPowerUps)
    query = query.filter(and_(models.PlayerPowerUps.id == id))

    player_power_ups_one = query.first()

    player_power_ups_one = (
        (
            player_power_ups_one.to_dict()
            if hasattr(player_power_ups_one, "to_dict")
            else vars(player_power_ups_one)
        )
        if player_power_ups_one
        else player_power_ups_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_power_ups_one": player_power_ups_one},
    }
    return res


async def post_player_power_ups(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerPowerUps,
):
    player_id: Union[int, float] = raw_data.player_id
    power_up_id: Union[int, float] = raw_data.power_up_id
    upgrade_level: Union[int, float] = raw_data.upgrade_level
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "player_id": player_id,
        "power_up_id": power_up_id,
        "updated_at_dt": updated_at_dt,
        "upgrade_level": upgrade_level,
    }
    new_player_power_ups = models.PlayerPowerUps(**record_to_be_added)
    db.add(new_player_power_ups)
    db.commit()
    db.refresh(new_player_power_ups)
    player_power_ups_inserted_record = new_player_power_ups.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_power_ups_inserted_record": player_power_ups_inserted_record},
    }
    return res


async def put_player_power_ups_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerPowerUpsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    power_up_id: Union[int, float] = raw_data.power_up_id
    upgrade_level: Union[int, float] = raw_data.upgrade_level
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerPowerUps)
    query = query.filter(and_(models.PlayerPowerUps.id == id))
    player_power_ups_edited_record = query.first()

    if player_power_ups_edited_record:
        for key, value in {
            "id": id,
            "player_id": player_id,
            "power_up_id": power_up_id,
            "updated_at_dt": updated_at_dt,
            "upgrade_level": upgrade_level,
        }.items():
            setattr(player_power_ups_edited_record, key, value)

        db.commit()

        db.refresh(player_power_ups_edited_record)

        player_power_ups_edited_record = (
            player_power_ups_edited_record.to_dict()
            if hasattr(player_power_ups_edited_record, "to_dict")
            else vars(player_power_ups_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_power_ups_edited_record": player_power_ups_edited_record},
    }
    return res


async def delete_player_power_ups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerPowerUps)
    query = query.filter(and_(models.PlayerPowerUps.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_power_ups_deleted = record_to_delete.to_dict()
    else:
        player_power_ups_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_power_ups_deleted": player_power_ups_deleted},
    }
    return res


async def get_battle_pass_seasons(
    request: Request,
    db: Session,
):

    query = db.query(models.BattlePassSeasons)

    battle_pass_seasons_all = query.all()
    battle_pass_seasons_all = (
        [new_data.to_dict() for new_data in battle_pass_seasons_all]
        if battle_pass_seasons_all
        else battle_pass_seasons_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_seasons_all": battle_pass_seasons_all},
    }
    return res


async def get_battle_pass_seasons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BattlePassSeasons)
    query = query.filter(and_(models.BattlePassSeasons.id == id))

    battle_pass_seasons_one = query.first()

    battle_pass_seasons_one = (
        (
            battle_pass_seasons_one.to_dict()
            if hasattr(battle_pass_seasons_one, "to_dict")
            else vars(battle_pass_seasons_one)
        )
        if battle_pass_seasons_one
        else battle_pass_seasons_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_seasons_one": battle_pass_seasons_one},
    }
    return res


async def post_battle_pass_seasons(
    request: Request,
    db: Session,
    raw_data: schemas.PostBattlePassSeasons,
):
    season_name: str = raw_data.season_name
    season_tag: str = raw_data.season_tag
    total_tiers: Union[int, float] = raw_data.total_tiers
    premium_cost_gems: Union[int, float] = raw_data.premium_cost_gems
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "end_date": end_date,
        "is_active": is_active,
        "season_tag": season_tag,
        "start_date": start_date,
        "season_name": season_name,
        "total_tiers": total_tiers,
        "created_at_dt": created_at_dt,
        "premium_cost_gems": premium_cost_gems,
    }
    new_battle_pass_seasons = models.BattlePassSeasons(**record_to_be_added)
    db.add(new_battle_pass_seasons)
    db.commit()
    db.refresh(new_battle_pass_seasons)
    battle_pass_seasons_inserted_record = new_battle_pass_seasons.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "battle_pass_seasons_inserted_record": battle_pass_seasons_inserted_record
        },
    }
    return res


async def put_battle_pass_seasons_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBattlePassSeasonsId,
):
    id: str = raw_data.id
    season_name: str = raw_data.season_name
    season_tag: str = raw_data.season_tag
    total_tiers: Union[int, float] = raw_data.total_tiers
    premium_cost_gems: Union[int, float] = raw_data.premium_cost_gems
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BattlePassSeasons)
    query = query.filter(and_(models.BattlePassSeasons.id == id))
    battle_pass_seasons_edited_record = query.first()

    if battle_pass_seasons_edited_record:
        for key, value in {
            "id": id,
            "end_date": end_date,
            "is_active": is_active,
            "season_tag": season_tag,
            "start_date": start_date,
            "season_name": season_name,
            "total_tiers": total_tiers,
            "created_at_dt": created_at_dt,
            "premium_cost_gems": premium_cost_gems,
        }.items():
            setattr(battle_pass_seasons_edited_record, key, value)

        db.commit()

        db.refresh(battle_pass_seasons_edited_record)

        battle_pass_seasons_edited_record = (
            battle_pass_seasons_edited_record.to_dict()
            if hasattr(battle_pass_seasons_edited_record, "to_dict")
            else vars(battle_pass_seasons_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "battle_pass_seasons_edited_record": battle_pass_seasons_edited_record
        },
    }
    return res


async def get_player_store_purchases(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerStorePurchases)

    player_store_purchases_all = query.all()
    player_store_purchases_all = (
        [new_data.to_dict() for new_data in player_store_purchases_all]
        if player_store_purchases_all
        else player_store_purchases_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_store_purchases_all": player_store_purchases_all},
    }
    return res


async def get_player_trail_effects(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerTrailEffects)

    player_trail_effects_all = query.all()
    player_trail_effects_all = (
        [new_data.to_dict() for new_data in player_trail_effects_all]
        if player_trail_effects_all
        else player_trail_effects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_trail_effects_all": player_trail_effects_all},
    }
    return res


async def get_player_trail_effects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerTrailEffects)
    query = query.filter(and_(models.PlayerTrailEffects.id == id))

    player_trail_effects_one = query.first()

    player_trail_effects_one = (
        (
            player_trail_effects_one.to_dict()
            if hasattr(player_trail_effects_one, "to_dict")
            else vars(player_trail_effects_one)
        )
        if player_trail_effects_one
        else player_trail_effects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_trail_effects_one": player_trail_effects_one},
    }
    return res


async def post_player_trail_effects(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerTrailEffects,
):
    player_id: Union[int, float] = raw_data.player_id
    trail_effect_id: Union[int, float] = raw_data.trail_effect_id
    is_equipped: Union[int, float] = raw_data.is_equipped
    acquired_at_dt: str = convert_to_datetime(raw_data.acquired_at_dt)

    record_to_be_added = {
        "player_id": player_id,
        "is_equipped": is_equipped,
        "acquired_at_dt": acquired_at_dt,
        "trail_effect_id": trail_effect_id,
    }
    new_player_trail_effects = models.PlayerTrailEffects(**record_to_be_added)
    db.add(new_player_trail_effects)
    db.commit()
    db.refresh(new_player_trail_effects)
    player_trail_effects_inserted_record = new_player_trail_effects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_trail_effects_inserted_record": player_trail_effects_inserted_record
        },
    }
    return res


async def put_player_trail_effects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerTrailEffectsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    trail_effect_id: Union[int, float] = raw_data.trail_effect_id
    is_equipped: Union[int, float] = raw_data.is_equipped
    acquired_at_dt: str = convert_to_datetime(raw_data.acquired_at_dt)

    query = db.query(models.PlayerTrailEffects)
    query = query.filter(and_(models.PlayerTrailEffects.id == id))
    player_trail_effects_edited_record = query.first()

    if player_trail_effects_edited_record:
        for key, value in {
            "id": id,
            "player_id": player_id,
            "is_equipped": is_equipped,
            "acquired_at_dt": acquired_at_dt,
            "trail_effect_id": trail_effect_id,
        }.items():
            setattr(player_trail_effects_edited_record, key, value)

        db.commit()

        db.refresh(player_trail_effects_edited_record)

        player_trail_effects_edited_record = (
            player_trail_effects_edited_record.to_dict()
            if hasattr(player_trail_effects_edited_record, "to_dict")
            else vars(player_trail_effects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_trail_effects_edited_record": player_trail_effects_edited_record
        },
    }
    return res


async def delete_player_trail_effects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerTrailEffects)
    query = query.filter(and_(models.PlayerTrailEffects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_trail_effects_deleted = record_to_delete.to_dict()
    else:
        player_trail_effects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_trail_effects_deleted": player_trail_effects_deleted},
    }
    return res


async def delete_battle_pass_seasons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BattlePassSeasons)
    query = query.filter(and_(models.BattlePassSeasons.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        battle_pass_seasons_deleted = record_to_delete.to_dict()
    else:
        battle_pass_seasons_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_seasons_deleted": battle_pass_seasons_deleted},
    }
    return res


async def get_player_mission_progress(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerMissionProgress)

    player_mission_progress_all = query.all()
    player_mission_progress_all = (
        [new_data.to_dict() for new_data in player_mission_progress_all]
        if player_mission_progress_all
        else player_mission_progress_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_mission_progress_all": player_mission_progress_all},
    }
    return res


async def get_player_mission_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerMissionProgress)
    query = query.filter(and_(models.PlayerMissionProgress.id == id))

    player_mission_progress_one = query.first()

    player_mission_progress_one = (
        (
            player_mission_progress_one.to_dict()
            if hasattr(player_mission_progress_one, "to_dict")
            else vars(player_mission_progress_one)
        )
        if player_mission_progress_one
        else player_mission_progress_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_mission_progress_one": player_mission_progress_one},
    }
    return res


async def post_player_mission_progress(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerMissionProgress,
):
    player_id: Union[int, float] = raw_data.player_id
    mission_id: Union[int, float] = raw_data.mission_id
    current_value: Union[int, float] = raw_data.current_value
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "player_id": player_id,
        "mission_id": mission_id,
        "is_completed": is_completed,
        "current_value": current_value,
        "updated_at_dt": updated_at_dt,
        "completed_at_dt": completed_at_dt,
    }
    new_player_mission_progress = models.PlayerMissionProgress(**record_to_be_added)
    db.add(new_player_mission_progress)
    db.commit()
    db.refresh(new_player_mission_progress)
    player_mission_progress_inserted_record = new_player_mission_progress.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_mission_progress_inserted_record": player_mission_progress_inserted_record
        },
    }
    return res


async def get_player_pets(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerPets)

    player_pets_all = query.all()
    player_pets_all = (
        [new_data.to_dict() for new_data in player_pets_all]
        if player_pets_all
        else player_pets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_pets_all": player_pets_all},
    }
    return res


async def get_characters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Characters)
    query = query.filter(and_(models.Characters.id == id))

    characters_one = query.first()

    characters_one = (
        (
            characters_one.to_dict()
            if hasattr(characters_one, "to_dict")
            else vars(characters_one)
        )
        if characters_one
        else characters_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_one": characters_one},
    }
    return res


async def post_characters(
    request: Request,
    db: Session,
    raw_data: schemas.PostCharacters,
):
    name: str = raw_data.name
    description: str = raw_data.description
    passive_ability: str = raw_data.passive_ability
    active_ability: str = raw_data.active_ability
    unlock_cost_coins: Union[int, float] = raw_data.unlock_cost_coins
    unlock_cost_gems: Union[int, float] = raw_data.unlock_cost_gems
    is_premium: Union[int, float] = raw_data.is_premium
    rarity_tier: str = raw_data.rarity_tier

    record_to_be_added = {
        "name": name,
        "is_premium": is_premium,
        "description": description,
        "rarity_tier": rarity_tier,
        "active_ability": active_ability,
        "passive_ability": passive_ability,
        "unlock_cost_gems": unlock_cost_gems,
        "unlock_cost_coins": unlock_cost_coins,
    }
    new_characters = models.Characters(**record_to_be_added)
    db.add(new_characters)
    db.commit()
    db.refresh(new_characters)
    characters_inserted_record = new_characters.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_inserted_record": characters_inserted_record},
    }
    return res


async def put_characters_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCharactersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    passive_ability: str = raw_data.passive_ability
    active_ability: str = raw_data.active_ability
    unlock_cost_coins: Union[int, float] = raw_data.unlock_cost_coins
    unlock_cost_gems: Union[int, float] = raw_data.unlock_cost_gems
    is_premium: Union[int, float] = raw_data.is_premium
    rarity_tier: str = raw_data.rarity_tier

    query = db.query(models.Characters)
    query = query.filter(and_(models.Characters.id == id))
    characters_edited_record = query.first()

    if characters_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_premium": is_premium,
            "description": description,
            "rarity_tier": rarity_tier,
            "active_ability": active_ability,
            "passive_ability": passive_ability,
            "unlock_cost_gems": unlock_cost_gems,
            "unlock_cost_coins": unlock_cost_coins,
        }.items():
            setattr(characters_edited_record, key, value)

        db.commit()

        db.refresh(characters_edited_record)

        characters_edited_record = (
            characters_edited_record.to_dict()
            if hasattr(characters_edited_record, "to_dict")
            else vars(characters_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_edited_record": characters_edited_record},
    }
    return res


async def delete_characters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Characters)
    query = query.filter(and_(models.Characters.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        characters_deleted = record_to_delete.to_dict()
    else:
        characters_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"characters_deleted": characters_deleted},
    }
    return res


async def get_player_battle_pass(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerBattlePass)

    player_battle_pass_all = query.all()
    player_battle_pass_all = (
        [new_data.to_dict() for new_data in player_battle_pass_all]
        if player_battle_pass_all
        else player_battle_pass_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_battle_pass_all": player_battle_pass_all},
    }
    return res


async def get_player_battle_pass_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerBattlePass)
    query = query.filter(and_(models.PlayerBattlePass.id == id))

    player_battle_pass_one = query.first()

    player_battle_pass_one = (
        (
            player_battle_pass_one.to_dict()
            if hasattr(player_battle_pass_one, "to_dict")
            else vars(player_battle_pass_one)
        )
        if player_battle_pass_one
        else player_battle_pass_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_battle_pass_one": player_battle_pass_one},
    }
    return res


async def post_player_battle_pass(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerBattlePass,
):
    player_id: Union[int, float] = raw_data.player_id
    season_id: Union[int, float] = raw_data.season_id
    is_premium: Union[int, float] = raw_data.is_premium
    current_tier: Union[int, float] = raw_data.current_tier
    purchased_at_dt: str = convert_to_datetime(raw_data.purchased_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "player_id": player_id,
        "season_id": season_id,
        "is_premium": is_premium,
        "current_tier": current_tier,
        "updated_at_dt": updated_at_dt,
        "purchased_at_dt": purchased_at_dt,
    }
    new_player_battle_pass = models.PlayerBattlePass(**record_to_be_added)
    db.add(new_player_battle_pass)
    db.commit()
    db.refresh(new_player_battle_pass)
    player_battle_pass_inserted_record = new_player_battle_pass.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_battle_pass_inserted_record": player_battle_pass_inserted_record
        },
    }
    return res


async def put_player_battle_pass_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerBattlePassId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    season_id: Union[int, float] = raw_data.season_id
    is_premium: Union[int, float] = raw_data.is_premium
    current_tier: Union[int, float] = raw_data.current_tier
    purchased_at_dt: str = convert_to_datetime(raw_data.purchased_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerBattlePass)
    query = query.filter(and_(models.PlayerBattlePass.id == id))
    player_battle_pass_edited_record = query.first()

    if player_battle_pass_edited_record:
        for key, value in {
            "id": id,
            "player_id": player_id,
            "season_id": season_id,
            "is_premium": is_premium,
            "current_tier": current_tier,
            "updated_at_dt": updated_at_dt,
            "purchased_at_dt": purchased_at_dt,
        }.items():
            setattr(player_battle_pass_edited_record, key, value)

        db.commit()

        db.refresh(player_battle_pass_edited_record)

        player_battle_pass_edited_record = (
            player_battle_pass_edited_record.to_dict()
            if hasattr(player_battle_pass_edited_record, "to_dict")
            else vars(player_battle_pass_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_battle_pass_edited_record": player_battle_pass_edited_record},
    }
    return res


async def delete_player_battle_pass_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerBattlePass)
    query = query.filter(and_(models.PlayerBattlePass.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_battle_pass_deleted = record_to_delete.to_dict()
    else:
        player_battle_pass_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_battle_pass_deleted": player_battle_pass_deleted},
    }
    return res


async def delete_daily_missions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyMissions)
    query = query.filter(and_(models.DailyMissions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_missions_deleted = record_to_delete.to_dict()
    else:
        daily_missions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_missions_deleted": daily_missions_deleted},
    }
    return res


async def post_achievement_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostAchievementBadges,
):
    badge_name: str = raw_data.badge_name
    description: str = raw_data.description
    badge_icon_url: str = raw_data.badge_icon_url
    criteria_type: str = raw_data.criteria_type
    criteria_value: Union[int, float] = raw_data.criteria_value
    reward_coins: Union[int, float] = raw_data.reward_coins
    reward_xp: Union[int, float] = raw_data.reward_xp

    record_to_be_added = {
        "reward_xp": reward_xp,
        "badge_name": badge_name,
        "description": description,
        "reward_coins": reward_coins,
        "criteria_type": criteria_type,
        "badge_icon_url": badge_icon_url,
        "criteria_value": criteria_value,
    }
    new_achievement_badges = models.AchievementBadges(**record_to_be_added)
    db.add(new_achievement_badges)
    db.commit()
    db.refresh(new_achievement_badges)
    achievement_badges_inserted_record = new_achievement_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "achievement_badges_inserted_record": achievement_badges_inserted_record
        },
    }
    return res


async def put_achievement_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAchievementBadgesId,
):
    id: str = raw_data.id
    badge_name: str = raw_data.badge_name
    description: str = raw_data.description
    badge_icon_url: str = raw_data.badge_icon_url
    criteria_type: str = raw_data.criteria_type
    criteria_value: Union[int, float] = raw_data.criteria_value
    reward_coins: Union[int, float] = raw_data.reward_coins
    reward_xp: Union[int, float] = raw_data.reward_xp

    query = db.query(models.AchievementBadges)
    query = query.filter(and_(models.AchievementBadges.id == id))
    achievement_badges_edited_record = query.first()

    if achievement_badges_edited_record:
        for key, value in {
            "id": id,
            "reward_xp": reward_xp,
            "badge_name": badge_name,
            "description": description,
            "reward_coins": reward_coins,
            "criteria_type": criteria_type,
            "badge_icon_url": badge_icon_url,
            "criteria_value": criteria_value,
        }.items():
            setattr(achievement_badges_edited_record, key, value)

        db.commit()

        db.refresh(achievement_badges_edited_record)

        achievement_badges_edited_record = (
            achievement_badges_edited_record.to_dict()
            if hasattr(achievement_badges_edited_record, "to_dict")
            else vars(achievement_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievement_badges_edited_record": achievement_badges_edited_record},
    }
    return res


async def delete_achievement_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AchievementBadges)
    query = query.filter(and_(models.AchievementBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        achievement_badges_deleted = record_to_delete.to_dict()
    else:
        achievement_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievement_badges_deleted": achievement_badges_deleted},
    }
    return res


async def get_power_ups(
    request: Request,
    db: Session,
):

    query = db.query(models.PowerUps)

    power_ups_all = query.all()
    power_ups_all = (
        [new_data.to_dict() for new_data in power_ups_all]
        if power_ups_all
        else power_ups_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"power_ups_all": power_ups_all},
    }
    return res


async def get_power_ups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PowerUps)
    query = query.filter(and_(models.PowerUps.id == id))

    power_ups_one = query.first()

    power_ups_one = (
        (
            power_ups_one.to_dict()
            if hasattr(power_ups_one, "to_dict")
            else vars(power_ups_one)
        )
        if power_ups_one
        else power_ups_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"power_ups_one": power_ups_one},
    }
    return res


async def get_player_store_purchases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerStorePurchases)
    query = query.filter(and_(models.PlayerStorePurchases.id == id))

    player_store_purchases_one = query.first()

    player_store_purchases_one = (
        (
            player_store_purchases_one.to_dict()
            if hasattr(player_store_purchases_one, "to_dict")
            else vars(player_store_purchases_one)
        )
        if player_store_purchases_one
        else player_store_purchases_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_store_purchases_one": player_store_purchases_one},
    }
    return res


async def post_player_store_purchases(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerStorePurchases,
):
    player_id: Union[int, float] = raw_data.player_id
    store_item_id: Union[int, float] = raw_data.store_item_id
    purchase_price_coins: Union[int, float] = raw_data.purchase_price_coins
    purchase_price_gems: Union[int, float] = raw_data.purchase_price_gems
    purchased_at_dt: str = convert_to_datetime(raw_data.purchased_at_dt)

    record_to_be_added = {
        "player_id": player_id,
        "store_item_id": store_item_id,
        "purchased_at_dt": purchased_at_dt,
        "purchase_price_gems": purchase_price_gems,
        "purchase_price_coins": purchase_price_coins,
    }
    new_player_store_purchases = models.PlayerStorePurchases(**record_to_be_added)
    db.add(new_player_store_purchases)
    db.commit()
    db.refresh(new_player_store_purchases)
    player_store_purchases_inserted_record = new_player_store_purchases.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_store_purchases_inserted_record": player_store_purchases_inserted_record
        },
    }
    return res


async def put_player_store_purchases_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerStorePurchasesId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    store_item_id: Union[int, float] = raw_data.store_item_id
    purchase_price_coins: Union[int, float] = raw_data.purchase_price_coins
    purchase_price_gems: Union[int, float] = raw_data.purchase_price_gems
    purchased_at_dt: str = convert_to_datetime(raw_data.purchased_at_dt)

    query = db.query(models.PlayerStorePurchases)
    query = query.filter(and_(models.PlayerStorePurchases.id == id))
    player_store_purchases_edited_record = query.first()

    if player_store_purchases_edited_record:
        for key, value in {
            "id": id,
            "player_id": player_id,
            "store_item_id": store_item_id,
            "purchased_at_dt": purchased_at_dt,
            "purchase_price_gems": purchase_price_gems,
            "purchase_price_coins": purchase_price_coins,
        }.items():
            setattr(player_store_purchases_edited_record, key, value)

        db.commit()

        db.refresh(player_store_purchases_edited_record)

        player_store_purchases_edited_record = (
            player_store_purchases_edited_record.to_dict()
            if hasattr(player_store_purchases_edited_record, "to_dict")
            else vars(player_store_purchases_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_store_purchases_edited_record": player_store_purchases_edited_record
        },
    }
    return res


async def delete_player_store_purchases_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerStorePurchases)
    query = query.filter(and_(models.PlayerStorePurchases.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_store_purchases_deleted = record_to_delete.to_dict()
    else:
        player_store_purchases_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_store_purchases_deleted": player_store_purchases_deleted},
    }
    return res


async def get_battle_pass_rewards(
    request: Request,
    db: Session,
):

    query = db.query(models.BattlePassRewards)

    battle_pass_rewards_all = query.all()
    battle_pass_rewards_all = (
        [new_data.to_dict() for new_data in battle_pass_rewards_all]
        if battle_pass_rewards_all
        else battle_pass_rewards_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_rewards_all": battle_pass_rewards_all},
    }
    return res


async def get_battle_pass_rewards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BattlePassRewards)
    query = query.filter(and_(models.BattlePassRewards.id == id))

    battle_pass_rewards_one = query.first()

    battle_pass_rewards_one = (
        (
            battle_pass_rewards_one.to_dict()
            if hasattr(battle_pass_rewards_one, "to_dict")
            else vars(battle_pass_rewards_one)
        )
        if battle_pass_rewards_one
        else battle_pass_rewards_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_rewards_one": battle_pass_rewards_one},
    }
    return res


async def post_battle_pass_rewards(
    request: Request,
    db: Session,
    raw_data: schemas.PostBattlePassRewards,
):
    season_id: Union[int, float] = raw_data.season_id
    tier: Union[int, float] = raw_data.tier
    is_premium_track: Union[int, float] = raw_data.is_premium_track
    reward_type: str = raw_data.reward_type
    reward_value: Union[int, float] = raw_data.reward_value
    cosmetic_item_id: Union[int, float] = raw_data.cosmetic_item_id
    description: str = raw_data.description

    record_to_be_added = {
        "tier": tier,
        "season_id": season_id,
        "description": description,
        "reward_type": reward_type,
        "reward_value": reward_value,
        "cosmetic_item_id": cosmetic_item_id,
        "is_premium_track": is_premium_track,
    }
    new_battle_pass_rewards = models.BattlePassRewards(**record_to_be_added)
    db.add(new_battle_pass_rewards)
    db.commit()
    db.refresh(new_battle_pass_rewards)
    battle_pass_rewards_inserted_record = new_battle_pass_rewards.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "battle_pass_rewards_inserted_record": battle_pass_rewards_inserted_record
        },
    }
    return res


async def put_battle_pass_rewards_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBattlePassRewardsId,
):
    id: str = raw_data.id
    season_id: Union[int, float] = raw_data.season_id
    tier: Union[int, float] = raw_data.tier
    is_premium_track: Union[int, float] = raw_data.is_premium_track
    reward_type: str = raw_data.reward_type
    reward_value: Union[int, float] = raw_data.reward_value
    cosmetic_item_id: Union[int, float] = raw_data.cosmetic_item_id
    description: str = raw_data.description

    query = db.query(models.BattlePassRewards)
    query = query.filter(and_(models.BattlePassRewards.id == id))
    battle_pass_rewards_edited_record = query.first()

    if battle_pass_rewards_edited_record:
        for key, value in {
            "id": id,
            "tier": tier,
            "season_id": season_id,
            "description": description,
            "reward_type": reward_type,
            "reward_value": reward_value,
            "cosmetic_item_id": cosmetic_item_id,
            "is_premium_track": is_premium_track,
        }.items():
            setattr(battle_pass_rewards_edited_record, key, value)

        db.commit()

        db.refresh(battle_pass_rewards_edited_record)

        battle_pass_rewards_edited_record = (
            battle_pass_rewards_edited_record.to_dict()
            if hasattr(battle_pass_rewards_edited_record, "to_dict")
            else vars(battle_pass_rewards_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "battle_pass_rewards_edited_record": battle_pass_rewards_edited_record
        },
    }
    return res


async def get_player_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerBadges)
    query = query.filter(and_(models.PlayerBadges.id == id))

    player_badges_one = query.first()

    player_badges_one = (
        (
            player_badges_one.to_dict()
            if hasattr(player_badges_one, "to_dict")
            else vars(player_badges_one)
        )
        if player_badges_one
        else player_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_badges_one": player_badges_one},
    }
    return res


async def delete_battle_pass_rewards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BattlePassRewards)
    query = query.filter(and_(models.BattlePassRewards.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        battle_pass_rewards_deleted = record_to_delete.to_dict()
    else:
        battle_pass_rewards_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battle_pass_rewards_deleted": battle_pass_rewards_deleted},
    }
    return res


async def get_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    leaderboard_entries_one = query.first()

    leaderboard_entries_one = (
        (
            leaderboard_entries_one.to_dict()
            if hasattr(leaderboard_entries_one, "to_dict")
            else vars(leaderboard_entries_one)
        )
        if leaderboard_entries_one
        else leaderboard_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_one": leaderboard_entries_one},
    }
    return res


async def post_leaderboard_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaderboardEntries,
):
    player_id: Union[int, float] = raw_data.player_id
    run_session_id: Union[int, float] = raw_data.run_session_id
    leaderboard_type: str = raw_data.leaderboard_type
    rank_position: Union[int, float] = raw_data.rank_position
    high_score: Union[int, float] = raw_data.high_score
    season_tag: str = raw_data.season_tag
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "player_id": player_id,
        "high_score": high_score,
        "season_tag": season_tag,
        "rank_position": rank_position,
        "recorded_at_dt": recorded_at_dt,
        "run_session_id": run_session_id,
        "leaderboard_type": leaderboard_type,
    }
    new_leaderboard_entries = models.LeaderboardEntries(**record_to_be_added)
    db.add(new_leaderboard_entries)
    db.commit()
    db.refresh(new_leaderboard_entries)
    leaderboard_entries_inserted_record = new_leaderboard_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_inserted_record": leaderboard_entries_inserted_record
        },
    }
    return res


async def put_leaderboard_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaderboardEntriesId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    run_session_id: Union[int, float] = raw_data.run_session_id
    leaderboard_type: str = raw_data.leaderboard_type
    rank_position: Union[int, float] = raw_data.rank_position
    high_score: Union[int, float] = raw_data.high_score
    season_tag: str = raw_data.season_tag
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))
    leaderboard_entries_edited_record = query.first()

    if leaderboard_entries_edited_record:
        for key, value in {
            "id": id,
            "player_id": player_id,
            "high_score": high_score,
            "season_tag": season_tag,
            "rank_position": rank_position,
            "recorded_at_dt": recorded_at_dt,
            "run_session_id": run_session_id,
            "leaderboard_type": leaderboard_type,
        }.items():
            setattr(leaderboard_entries_edited_record, key, value)

        db.commit()

        db.refresh(leaderboard_entries_edited_record)

        leaderboard_entries_edited_record = (
            leaderboard_entries_edited_record.to_dict()
            if hasattr(leaderboard_entries_edited_record, "to_dict")
            else vars(leaderboard_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_edited_record": leaderboard_entries_edited_record
        },
    }
    return res


async def delete_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leaderboard_entries_deleted = record_to_delete.to_dict()
    else:
        leaderboard_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_deleted": leaderboard_entries_deleted},
    }
    return res


async def get_player_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerBadges)

    player_badges_all = query.all()
    player_badges_all = (
        [new_data.to_dict() for new_data in player_badges_all]
        if player_badges_all
        else player_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_badges_all": player_badges_all},
    }
    return res


async def post_player_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerBadges,
):
    player_id: Union[int, float] = raw_data.player_id
    badge_id: Union[int, float] = raw_data.badge_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    record_to_be_added = {
        "badge_id": badge_id,
        "player_id": player_id,
        "earned_at_dt": earned_at_dt,
    }
    new_player_badges = models.PlayerBadges(**record_to_be_added)
    db.add(new_player_badges)
    db.commit()
    db.refresh(new_player_badges)
    player_badges_inserted_record = new_player_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_badges_inserted_record": player_badges_inserted_record},
    }
    return res


async def put_player_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerBadgesId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    badge_id: Union[int, float] = raw_data.badge_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    query = db.query(models.PlayerBadges)
    query = query.filter(and_(models.PlayerBadges.id == id))
    player_badges_edited_record = query.first()

    if player_badges_edited_record:
        for key, value in {
            "id": id,
            "badge_id": badge_id,
            "player_id": player_id,
            "earned_at_dt": earned_at_dt,
        }.items():
            setattr(player_badges_edited_record, key, value)

        db.commit()

        db.refresh(player_badges_edited_record)

        player_badges_edited_record = (
            player_badges_edited_record.to_dict()
            if hasattr(player_badges_edited_record, "to_dict")
            else vars(player_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_badges_edited_record": player_badges_edited_record},
    }
    return res


async def delete_player_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerBadges)
    query = query.filter(and_(models.PlayerBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_badges_deleted = record_to_delete.to_dict()
    else:
        player_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_badges_deleted": player_badges_deleted},
    }
    return res


async def put_player_mission_progress_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerMissionProgressId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    mission_id: Union[int, float] = raw_data.mission_id
    current_value: Union[int, float] = raw_data.current_value
    is_completed: Union[int, float] = raw_data.is_completed
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerMissionProgress)
    query = query.filter(and_(models.PlayerMissionProgress.id == id))
    player_mission_progress_edited_record = query.first()

    if player_mission_progress_edited_record:
        for key, value in {
            "id": id,
            "player_id": player_id,
            "mission_id": mission_id,
            "is_completed": is_completed,
            "current_value": current_value,
            "updated_at_dt": updated_at_dt,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(player_mission_progress_edited_record, key, value)

        db.commit()

        db.refresh(player_mission_progress_edited_record)

        player_mission_progress_edited_record = (
            player_mission_progress_edited_record.to_dict()
            if hasattr(player_mission_progress_edited_record, "to_dict")
            else vars(player_mission_progress_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_mission_progress_edited_record": player_mission_progress_edited_record
        },
    }
    return res


async def delete_player_mission_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerMissionProgress)
    query = query.filter(and_(models.PlayerMissionProgress.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_mission_progress_deleted = record_to_delete.to_dict()
    else:
        player_mission_progress_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_mission_progress_deleted": player_mission_progress_deleted},
    }
    return res


async def get_player_pets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerPets)
    query = query.filter(and_(models.PlayerPets.id == id))

    player_pets_one = query.first()

    player_pets_one = (
        (
            player_pets_one.to_dict()
            if hasattr(player_pets_one, "to_dict")
            else vars(player_pets_one)
        )
        if player_pets_one
        else player_pets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_pets_one": player_pets_one},
    }
    return res


async def post_player_pets(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerPets,
):
    player_id: Union[int, float] = raw_data.player_id
    pet_id: Union[int, float] = raw_data.pet_id
    is_equipped: Union[int, float] = raw_data.is_equipped
    acquired_at_dt: str = convert_to_datetime(raw_data.acquired_at_dt)

    record_to_be_added = {
        "pet_id": pet_id,
        "player_id": player_id,
        "is_equipped": is_equipped,
        "acquired_at_dt": acquired_at_dt,
    }
    new_player_pets = models.PlayerPets(**record_to_be_added)
    db.add(new_player_pets)
    db.commit()
    db.refresh(new_player_pets)
    player_pets_inserted_record = new_player_pets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_pets_inserted_record": player_pets_inserted_record},
    }
    return res


async def put_player_pets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerPetsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    pet_id: Union[int, float] = raw_data.pet_id
    is_equipped: Union[int, float] = raw_data.is_equipped
    acquired_at_dt: str = convert_to_datetime(raw_data.acquired_at_dt)

    query = db.query(models.PlayerPets)
    query = query.filter(and_(models.PlayerPets.id == id))
    player_pets_edited_record = query.first()

    if player_pets_edited_record:
        for key, value in {
            "id": id,
            "pet_id": pet_id,
            "player_id": player_id,
            "is_equipped": is_equipped,
            "acquired_at_dt": acquired_at_dt,
        }.items():
            setattr(player_pets_edited_record, key, value)

        db.commit()

        db.refresh(player_pets_edited_record)

        player_pets_edited_record = (
            player_pets_edited_record.to_dict()
            if hasattr(player_pets_edited_record, "to_dict")
            else vars(player_pets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_pets_edited_record": player_pets_edited_record},
    }
    return res


async def delete_player_pets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerPets)
    query = query.filter(and_(models.PlayerPets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_pets_deleted = record_to_delete.to_dict()
    else:
        player_pets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_pets_deleted": player_pets_deleted},
    }
    return res


async def get_character_skins(
    request: Request,
    db: Session,
):

    query = db.query(models.CharacterSkins)

    character_skins_all = query.all()
    character_skins_all = (
        [new_data.to_dict() for new_data in character_skins_all]
        if character_skins_all
        else character_skins_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"character_skins_all": character_skins_all},
    }
    return res


async def get_character_skins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CharacterSkins)
    query = query.filter(and_(models.CharacterSkins.id == id))

    character_skins_one = query.first()

    character_skins_one = (
        (
            character_skins_one.to_dict()
            if hasattr(character_skins_one, "to_dict")
            else vars(character_skins_one)
        )
        if character_skins_one
        else character_skins_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"character_skins_one": character_skins_one},
    }
    return res


async def post_character_skins(
    request: Request,
    db: Session,
    raw_data: schemas.PostCharacterSkins,
):
    character_id: Union[int, float] = raw_data.character_id
    skin_name: str = raw_data.skin_name
    description: str = raw_data.description
    cost_coins: Union[int, float] = raw_data.cost_coins
    cost_gems: Union[int, float] = raw_data.cost_gems
    rarity_tier: str = raw_data.rarity_tier
    is_premium: Union[int, float] = raw_data.is_premium
    preview_url: str = raw_data.preview_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "cost_gems": cost_gems,
        "skin_name": skin_name,
        "cost_coins": cost_coins,
        "is_premium": is_premium,
        "description": description,
        "preview_url": preview_url,
        "rarity_tier": rarity_tier,
        "character_id": character_id,
        "created_at_dt": created_at_dt,
    }
    new_character_skins = models.CharacterSkins(**record_to_be_added)
    db.add(new_character_skins)
    db.commit()
    db.refresh(new_character_skins)
    character_skins_inserted_record = new_character_skins.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"character_skins_inserted_record": character_skins_inserted_record},
    }
    return res


async def put_character_skins_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCharacterSkinsId,
):
    id: str = raw_data.id
    character_id: Union[int, float] = raw_data.character_id
    skin_name: str = raw_data.skin_name
    description: str = raw_data.description
    cost_coins: Union[int, float] = raw_data.cost_coins
    cost_gems: Union[int, float] = raw_data.cost_gems
    rarity_tier: str = raw_data.rarity_tier
    is_premium: Union[int, float] = raw_data.is_premium
    preview_url: str = raw_data.preview_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CharacterSkins)
    query = query.filter(and_(models.CharacterSkins.id == id))
    character_skins_edited_record = query.first()

    if character_skins_edited_record:
        for key, value in {
            "id": id,
            "cost_gems": cost_gems,
            "skin_name": skin_name,
            "cost_coins": cost_coins,
            "is_premium": is_premium,
            "description": description,
            "preview_url": preview_url,
            "rarity_tier": rarity_tier,
            "character_id": character_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(character_skins_edited_record, key, value)

        db.commit()

        db.refresh(character_skins_edited_record)

        character_skins_edited_record = (
            character_skins_edited_record.to_dict()
            if hasattr(character_skins_edited_record, "to_dict")
            else vars(character_skins_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"character_skins_edited_record": character_skins_edited_record},
    }
    return res


async def get_player_bans(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerBans)

    player_bans_all = query.all()
    player_bans_all = (
        [new_data.to_dict() for new_data in player_bans_all]
        if player_bans_all
        else player_bans_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_bans_all": player_bans_all},
    }
    return res


async def delete_character_skins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CharacterSkins)
    query = query.filter(and_(models.CharacterSkins.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        character_skins_deleted = record_to_delete.to_dict()
    else:
        character_skins_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"character_skins_deleted": character_skins_deleted},
    }
    return res


async def get_player_friends(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerFriends)

    player_friends_all = query.all()
    player_friends_all = (
        [new_data.to_dict() for new_data in player_friends_all]
        if player_friends_all
        else player_friends_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_friends_all": player_friends_all},
    }
    return res


async def get_player_friends_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerFriends)
    query = query.filter(and_(models.PlayerFriends.id == id))

    player_friends_one = query.first()

    player_friends_one = (
        (
            player_friends_one.to_dict()
            if hasattr(player_friends_one, "to_dict")
            else vars(player_friends_one)
        )
        if player_friends_one
        else player_friends_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_friends_one": player_friends_one},
    }
    return res


async def post_player_friends(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerFriends,
):
    player_id: Union[int, float] = raw_data.player_id
    friend_player_id: Union[int, float] = raw_data.friend_player_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "player_id": player_id,
        "created_at_dt": created_at_dt,
        "friend_player_id": friend_player_id,
    }
    new_player_friends = models.PlayerFriends(**record_to_be_added)
    db.add(new_player_friends)
    db.commit()
    db.refresh(new_player_friends)
    player_friends_inserted_record = new_player_friends.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_friends_inserted_record": player_friends_inserted_record},
    }
    return res


async def put_player_friends_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerFriendsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    friend_player_id: Union[int, float] = raw_data.friend_player_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PlayerFriends)
    query = query.filter(and_(models.PlayerFriends.id == id))
    player_friends_edited_record = query.first()

    if player_friends_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "player_id": player_id,
            "created_at_dt": created_at_dt,
            "friend_player_id": friend_player_id,
        }.items():
            setattr(player_friends_edited_record, key, value)

        db.commit()

        db.refresh(player_friends_edited_record)

        player_friends_edited_record = (
            player_friends_edited_record.to_dict()
            if hasattr(player_friends_edited_record, "to_dict")
            else vars(player_friends_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_friends_edited_record": player_friends_edited_record},
    }
    return res


async def get_player_bans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerBans)
    query = query.filter(and_(models.PlayerBans.id == id))

    player_bans_one = query.first()

    player_bans_one = (
        (
            player_bans_one.to_dict()
            if hasattr(player_bans_one, "to_dict")
            else vars(player_bans_one)
        )
        if player_bans_one
        else player_bans_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_bans_one": player_bans_one},
    }
    return res


async def post_player_bans(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerBans,
):
    player_id: Union[int, float] = raw_data.player_id
    banned_by_admin_id: Union[int, float] = raw_data.banned_by_admin_id
    reason: str = raw_data.reason
    is_active: Union[int, float] = raw_data.is_active
    banned_at_dt: str = convert_to_datetime(raw_data.banned_at_dt)
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)

    record_to_be_added = {
        "reason": reason,
        "is_active": is_active,
        "player_id": player_id,
        "banned_at_dt": banned_at_dt,
        "expires_at_dt": expires_at_dt,
        "banned_by_admin_id": banned_by_admin_id,
    }
    new_player_bans = models.PlayerBans(**record_to_be_added)
    db.add(new_player_bans)
    db.commit()
    db.refresh(new_player_bans)
    player_bans_inserted_record = new_player_bans.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_bans_inserted_record": player_bans_inserted_record},
    }
    return res


async def put_player_bans_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerBansId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    banned_by_admin_id: Union[int, float] = raw_data.banned_by_admin_id
    reason: str = raw_data.reason
    is_active: Union[int, float] = raw_data.is_active
    banned_at_dt: str = convert_to_datetime(raw_data.banned_at_dt)
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)

    query = db.query(models.PlayerBans)
    query = query.filter(and_(models.PlayerBans.id == id))
    player_bans_edited_record = query.first()

    if player_bans_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "is_active": is_active,
            "player_id": player_id,
            "banned_at_dt": banned_at_dt,
            "expires_at_dt": expires_at_dt,
            "banned_by_admin_id": banned_by_admin_id,
        }.items():
            setattr(player_bans_edited_record, key, value)

        db.commit()

        db.refresh(player_bans_edited_record)

        player_bans_edited_record = (
            player_bans_edited_record.to_dict()
            if hasattr(player_bans_edited_record, "to_dict")
            else vars(player_bans_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_bans_edited_record": player_bans_edited_record},
    }
    return res


async def delete_player_bans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerBans)
    query = query.filter(and_(models.PlayerBans.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_bans_deleted = record_to_delete.to_dict()
    else:
        player_bans_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_bans_deleted": player_bans_deleted},
    }
    return res


async def put_companion_pets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCompanionPetsId,
):
    id: str = raw_data.id
    pet_name: str = raw_data.pet_name
    description: str = raw_data.description
    passive_bonus: str = raw_data.passive_bonus
    cost_coins: Union[int, float] = raw_data.cost_coins
    cost_gems: Union[int, float] = raw_data.cost_gems
    rarity_tier: str = raw_data.rarity_tier
    preview_url: str = raw_data.preview_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CompanionPets)
    query = query.filter(and_(models.CompanionPets.id == id))
    companion_pets_edited_record = query.first()

    if companion_pets_edited_record:
        for key, value in {
            "id": id,
            "pet_name": pet_name,
            "cost_gems": cost_gems,
            "is_active": is_active,
            "cost_coins": cost_coins,
            "description": description,
            "preview_url": preview_url,
            "rarity_tier": rarity_tier,
            "created_at_dt": created_at_dt,
            "passive_bonus": passive_bonus,
        }.items():
            setattr(companion_pets_edited_record, key, value)

        db.commit()

        db.refresh(companion_pets_edited_record)

        companion_pets_edited_record = (
            companion_pets_edited_record.to_dict()
            if hasattr(companion_pets_edited_record, "to_dict")
            else vars(companion_pets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companion_pets_edited_record": companion_pets_edited_record},
    }
    return res


async def delete_companion_pets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanionPets)
    query = query.filter(and_(models.CompanionPets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        companion_pets_deleted = record_to_delete.to_dict()
    else:
        companion_pets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companion_pets_deleted": companion_pets_deleted},
    }
    return res


async def get_players(
    request: Request,
    db: Session,
):

    query = db.query(models.Players)

    players_all = query.all()
    players_all = (
        [new_data.to_dict() for new_data in players_all] if players_all else players_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_all": players_all},
    }
    return res


async def get_players_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Players)
    query = query.filter(and_(models.Players.id == id))

    players_one = query.first()

    players_one = (
        (
            players_one.to_dict()
            if hasattr(players_one, "to_dict")
            else vars(players_one)
        )
        if players_one
        else players_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_one": players_one},
    }
    return res


async def post_players(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayers,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    total_coins: Union[int, float] = raw_data.total_coins
    shadow_gems: Union[int, float] = raw_data.shadow_gems
    current_xp: Union[int, float] = raw_data.current_xp
    player_rank: Union[int, float] = raw_data.player_rank
    battle_pass_tier: Union[int, float] = raw_data.battle_pass_tier
    battle_pass_is_premium: Union[int, float] = raw_data.battle_pass_is_premium
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "current_xp": current_xp,
        "player_rank": player_rank,
        "shadow_gems": shadow_gems,
        "total_coins": total_coins,
        "created_at_dt": created_at_dt,
        "battle_pass_tier": battle_pass_tier,
        "battle_pass_is_premium": battle_pass_is_premium,
    }
    new_players = models.Players(**record_to_be_added)
    db.add(new_players)
    db.commit()
    db.refresh(new_players)
    players_inserted_record = new_players.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_inserted_record": players_inserted_record},
    }
    return res


async def delete_player_friends_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerFriends)
    query = query.filter(and_(models.PlayerFriends.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_friends_deleted = record_to_delete.to_dict()
    else:
        player_friends_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_friends_deleted": player_friends_deleted},
    }
    return res


async def put_player_skins_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerSkinsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    skin_id: Union[int, float] = raw_data.skin_id
    is_equipped: Union[int, float] = raw_data.is_equipped
    acquired_at_dt: str = convert_to_datetime(raw_data.acquired_at_dt)

    query = db.query(models.PlayerSkins)
    query = query.filter(and_(models.PlayerSkins.id == id))
    player_skins_edited_record = query.first()

    if player_skins_edited_record:
        for key, value in {
            "id": id,
            "skin_id": skin_id,
            "player_id": player_id,
            "is_equipped": is_equipped,
            "acquired_at_dt": acquired_at_dt,
        }.items():
            setattr(player_skins_edited_record, key, value)

        db.commit()

        db.refresh(player_skins_edited_record)

        player_skins_edited_record = (
            player_skins_edited_record.to_dict()
            if hasattr(player_skins_edited_record, "to_dict")
            else vars(player_skins_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_skins_edited_record": player_skins_edited_record},
    }
    return res


async def delete_player_skins_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerSkins)
    query = query.filter(and_(models.PlayerSkins.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_skins_deleted = record_to_delete.to_dict()
    else:
        player_skins_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_skins_deleted": player_skins_deleted},
    }
    return res


async def put_players_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    total_coins: Union[int, float] = raw_data.total_coins
    shadow_gems: Union[int, float] = raw_data.shadow_gems
    current_xp: Union[int, float] = raw_data.current_xp
    player_rank: Union[int, float] = raw_data.player_rank
    battle_pass_tier: Union[int, float] = raw_data.battle_pass_tier
    battle_pass_is_premium: Union[int, float] = raw_data.battle_pass_is_premium
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Players)
    query = query.filter(and_(models.Players.id == id))
    players_edited_record = query.first()

    if players_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "username": username,
            "avatar_url": avatar_url,
            "current_xp": current_xp,
            "player_rank": player_rank,
            "shadow_gems": shadow_gems,
            "total_coins": total_coins,
            "created_at_dt": created_at_dt,
            "battle_pass_tier": battle_pass_tier,
            "battle_pass_is_premium": battle_pass_is_premium,
        }.items():
            setattr(players_edited_record, key, value)

        db.commit()

        db.refresh(players_edited_record)

        players_edited_record = (
            players_edited_record.to_dict()
            if hasattr(players_edited_record, "to_dict")
            else vars(players_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_edited_record": players_edited_record},
    }
    return res


async def delete_players_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Players)
    query = query.filter(and_(models.Players.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        players_deleted = record_to_delete.to_dict()
    else:
        players_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"players_deleted": players_deleted},
    }
    return res


async def get_trail_effects(
    request: Request,
    db: Session,
):

    query = db.query(models.TrailEffects)

    trail_effects_all = query.all()
    trail_effects_all = (
        [new_data.to_dict() for new_data in trail_effects_all]
        if trail_effects_all
        else trail_effects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trail_effects_all": trail_effects_all},
    }
    return res


async def get_trail_effects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TrailEffects)
    query = query.filter(and_(models.TrailEffects.id == id))

    trail_effects_one = query.first()

    trail_effects_one = (
        (
            trail_effects_one.to_dict()
            if hasattr(trail_effects_one, "to_dict")
            else vars(trail_effects_one)
        )
        if trail_effects_one
        else trail_effects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trail_effects_one": trail_effects_one},
    }
    return res


async def post_trail_effects(
    request: Request,
    db: Session,
    raw_data: schemas.PostTrailEffects,
):
    effect_name: str = raw_data.effect_name
    description: str = raw_data.description
    cost_coins: Union[int, float] = raw_data.cost_coins
    cost_gems: Union[int, float] = raw_data.cost_gems
    rarity_tier: str = raw_data.rarity_tier
    preview_url: str = raw_data.preview_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "cost_gems": cost_gems,
        "is_active": is_active,
        "cost_coins": cost_coins,
        "description": description,
        "effect_name": effect_name,
        "preview_url": preview_url,
        "rarity_tier": rarity_tier,
        "created_at_dt": created_at_dt,
    }
    new_trail_effects = models.TrailEffects(**record_to_be_added)
    db.add(new_trail_effects)
    db.commit()
    db.refresh(new_trail_effects)
    trail_effects_inserted_record = new_trail_effects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trail_effects_inserted_record": trail_effects_inserted_record},
    }
    return res


async def put_trail_effects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTrailEffectsId,
):
    id: str = raw_data.id
    effect_name: str = raw_data.effect_name
    description: str = raw_data.description
    cost_coins: Union[int, float] = raw_data.cost_coins
    cost_gems: Union[int, float] = raw_data.cost_gems
    rarity_tier: str = raw_data.rarity_tier
    preview_url: str = raw_data.preview_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TrailEffects)
    query = query.filter(and_(models.TrailEffects.id == id))
    trail_effects_edited_record = query.first()

    if trail_effects_edited_record:
        for key, value in {
            "id": id,
            "cost_gems": cost_gems,
            "is_active": is_active,
            "cost_coins": cost_coins,
            "description": description,
            "effect_name": effect_name,
            "preview_url": preview_url,
            "rarity_tier": rarity_tier,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(trail_effects_edited_record, key, value)

        db.commit()

        db.refresh(trail_effects_edited_record)

        trail_effects_edited_record = (
            trail_effects_edited_record.to_dict()
            if hasattr(trail_effects_edited_record, "to_dict")
            else vars(trail_effects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trail_effects_edited_record": trail_effects_edited_record},
    }
    return res


async def delete_trail_effects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TrailEffects)
    query = query.filter(and_(models.TrailEffects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        trail_effects_deleted = record_to_delete.to_dict()
    else:
        trail_effects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trail_effects_deleted": trail_effects_deleted},
    }
    return res


async def get_store_items(
    request: Request,
    db: Session,
):

    query = db.query(models.StoreItems)

    store_items_all = query.all()
    store_items_all = (
        [new_data.to_dict() for new_data in store_items_all]
        if store_items_all
        else store_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"store_items_all": store_items_all},
    }
    return res


async def get_store_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoreItems)
    query = query.filter(and_(models.StoreItems.id == id))

    store_items_one = query.first()

    store_items_one = (
        (
            store_items_one.to_dict()
            if hasattr(store_items_one, "to_dict")
            else vars(store_items_one)
        )
        if store_items_one
        else store_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"store_items_one": store_items_one},
    }
    return res


async def post_store_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostStoreItems,
):
    item_name: str = raw_data.item_name
    item_type: str = raw_data.item_type
    description: str = raw_data.description
    cost_coins: Union[int, float] = raw_data.cost_coins
    cost_gems: Union[int, float] = raw_data.cost_gems
    is_limited_time: Union[int, float] = raw_data.is_limited_time
    available_from_dt: str = convert_to_datetime(raw_data.available_from_dt)
    available_until_dt: str = convert_to_datetime(raw_data.available_until_dt)
    preview_url: str = raw_data.preview_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "cost_gems": cost_gems,
        "is_active": is_active,
        "item_name": item_name,
        "item_type": item_type,
        "cost_coins": cost_coins,
        "description": description,
        "preview_url": preview_url,
        "created_at_dt": created_at_dt,
        "is_limited_time": is_limited_time,
        "available_from_dt": available_from_dt,
        "available_until_dt": available_until_dt,
    }
    new_store_items = models.StoreItems(**record_to_be_added)
    db.add(new_store_items)
    db.commit()
    db.refresh(new_store_items)
    store_items_inserted_record = new_store_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"store_items_inserted_record": store_items_inserted_record},
    }
    return res


async def put_store_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoreItemsId,
):
    id: str = raw_data.id
    item_name: str = raw_data.item_name
    item_type: str = raw_data.item_type
    description: str = raw_data.description
    cost_coins: Union[int, float] = raw_data.cost_coins
    cost_gems: Union[int, float] = raw_data.cost_gems
    is_limited_time: Union[int, float] = raw_data.is_limited_time
    available_from_dt: str = convert_to_datetime(raw_data.available_from_dt)
    available_until_dt: str = convert_to_datetime(raw_data.available_until_dt)
    preview_url: str = raw_data.preview_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StoreItems)
    query = query.filter(and_(models.StoreItems.id == id))
    store_items_edited_record = query.first()

    if store_items_edited_record:
        for key, value in {
            "id": id,
            "cost_gems": cost_gems,
            "is_active": is_active,
            "item_name": item_name,
            "item_type": item_type,
            "cost_coins": cost_coins,
            "description": description,
            "preview_url": preview_url,
            "created_at_dt": created_at_dt,
            "is_limited_time": is_limited_time,
            "available_from_dt": available_from_dt,
            "available_until_dt": available_until_dt,
        }.items():
            setattr(store_items_edited_record, key, value)

        db.commit()

        db.refresh(store_items_edited_record)

        store_items_edited_record = (
            store_items_edited_record.to_dict()
            if hasattr(store_items_edited_record, "to_dict")
            else vars(store_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"store_items_edited_record": store_items_edited_record},
    }
    return res


async def post_power_ups(
    request: Request,
    db: Session,
    raw_data: schemas.PostPowerUps,
):
    name: str = raw_data.name
    description: str = raw_data.description
    effect_type: str = raw_data.effect_type
    base_duration_seconds: Union[int, float] = raw_data.base_duration_seconds
    upgrade_cost_coins: Union[int, float] = raw_data.upgrade_cost_coins
    max_upgrade_level: Union[int, float] = raw_data.max_upgrade_level

    record_to_be_added = {
        "name": name,
        "description": description,
        "effect_type": effect_type,
        "max_upgrade_level": max_upgrade_level,
        "upgrade_cost_coins": upgrade_cost_coins,
        "base_duration_seconds": base_duration_seconds,
    }
    new_power_ups = models.PowerUps(**record_to_be_added)
    db.add(new_power_ups)
    db.commit()
    db.refresh(new_power_ups)
    power_ups_inserted_record = new_power_ups.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"power_ups_inserted_record": power_ups_inserted_record},
    }
    return res


async def delete_store_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StoreItems)
    query = query.filter(and_(models.StoreItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        store_items_deleted = record_to_delete.to_dict()
    else:
        store_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"store_items_deleted": store_items_deleted},
    }
    return res


async def get_world_environments(
    request: Request,
    db: Session,
):

    query = db.query(models.WorldEnvironments)

    world_environments_all = query.all()
    world_environments_all = (
        [new_data.to_dict() for new_data in world_environments_all]
        if world_environments_all
        else world_environments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"world_environments_all": world_environments_all},
    }
    return res


async def get_world_environments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorldEnvironments)
    query = query.filter(and_(models.WorldEnvironments.id == id))

    world_environments_one = query.first()

    world_environments_one = (
        (
            world_environments_one.to_dict()
            if hasattr(world_environments_one, "to_dict")
            else vars(world_environments_one)
        )
        if world_environments_one
        else world_environments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"world_environments_one": world_environments_one},
    }
    return res


async def post_world_environments(
    request: Request,
    db: Session,
    raw_data: schemas.PostWorldEnvironments,
):
    env_key: str = raw_data.env_key
    display_name: str = raw_data.display_name
    description: str = raw_data.description
    unlock_rank_required: Union[int, float] = raw_data.unlock_rank_required
    ambient_music_url: str = raw_data.ambient_music_url
    thumbnail_url: str = raw_data.thumbnail_url
    is_active: Union[int, float] = raw_data.is_active

    record_to_be_added = {
        "env_key": env_key,
        "is_active": is_active,
        "description": description,
        "display_name": display_name,
        "thumbnail_url": thumbnail_url,
        "ambient_music_url": ambient_music_url,
        "unlock_rank_required": unlock_rank_required,
    }
    new_world_environments = models.WorldEnvironments(**record_to_be_added)
    db.add(new_world_environments)
    db.commit()
    db.refresh(new_world_environments)
    world_environments_inserted_record = new_world_environments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "world_environments_inserted_record": world_environments_inserted_record
        },
    }
    return res


async def get_run_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.RunSessions)

    run_sessions_all = query.all()
    run_sessions_all = (
        [new_data.to_dict() for new_data in run_sessions_all]
        if run_sessions_all
        else run_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"run_sessions_all": run_sessions_all},
    }
    return res


async def put_world_environments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWorldEnvironmentsId,
):
    id: str = raw_data.id
    env_key: str = raw_data.env_key
    display_name: str = raw_data.display_name
    description: str = raw_data.description
    unlock_rank_required: Union[int, float] = raw_data.unlock_rank_required
    ambient_music_url: str = raw_data.ambient_music_url
    thumbnail_url: str = raw_data.thumbnail_url
    is_active: Union[int, float] = raw_data.is_active

    query = db.query(models.WorldEnvironments)
    query = query.filter(and_(models.WorldEnvironments.id == id))
    world_environments_edited_record = query.first()

    if world_environments_edited_record:
        for key, value in {
            "id": id,
            "env_key": env_key,
            "is_active": is_active,
            "description": description,
            "display_name": display_name,
            "thumbnail_url": thumbnail_url,
            "ambient_music_url": ambient_music_url,
            "unlock_rank_required": unlock_rank_required,
        }.items():
            setattr(world_environments_edited_record, key, value)

        db.commit()

        db.refresh(world_environments_edited_record)

        world_environments_edited_record = (
            world_environments_edited_record.to_dict()
            if hasattr(world_environments_edited_record, "to_dict")
            else vars(world_environments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"world_environments_edited_record": world_environments_edited_record},
    }
    return res


async def delete_world_environments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WorldEnvironments)
    query = query.filter(and_(models.WorldEnvironments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        world_environments_deleted = record_to_delete.to_dict()
    else:
        world_environments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"world_environments_deleted": world_environments_deleted},
    }
    return res


async def put_power_ups_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPowerUpsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    effect_type: str = raw_data.effect_type
    base_duration_seconds: Union[int, float] = raw_data.base_duration_seconds
    upgrade_cost_coins: Union[int, float] = raw_data.upgrade_cost_coins
    max_upgrade_level: Union[int, float] = raw_data.max_upgrade_level

    query = db.query(models.PowerUps)
    query = query.filter(and_(models.PowerUps.id == id))
    power_ups_edited_record = query.first()

    if power_ups_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "description": description,
            "effect_type": effect_type,
            "max_upgrade_level": max_upgrade_level,
            "upgrade_cost_coins": upgrade_cost_coins,
            "base_duration_seconds": base_duration_seconds,
        }.items():
            setattr(power_ups_edited_record, key, value)

        db.commit()

        db.refresh(power_ups_edited_record)

        power_ups_edited_record = (
            power_ups_edited_record.to_dict()
            if hasattr(power_ups_edited_record, "to_dict")
            else vars(power_ups_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"power_ups_edited_record": power_ups_edited_record},
    }
    return res


async def delete_power_ups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PowerUps)
    query = query.filter(and_(models.PowerUps.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        power_ups_deleted = record_to_delete.to_dict()
    else:
        power_ups_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"power_ups_deleted": power_ups_deleted},
    }
    return res


async def get_run_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RunSessions)
    query = query.filter(and_(models.RunSessions.id == id))

    run_sessions_one = query.first()

    run_sessions_one = (
        (
            run_sessions_one.to_dict()
            if hasattr(run_sessions_one, "to_dict")
            else vars(run_sessions_one)
        )
        if run_sessions_one
        else run_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"run_sessions_one": run_sessions_one},
    }
    return res


async def post_run_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostRunSessions,
):
    player_id: Union[int, float] = raw_data.player_id
    character_id: Union[int, float] = raw_data.character_id
    world_environment_id: Union[int, float] = raw_data.world_environment_id
    score: Union[int, float] = raw_data.score
    distance_meters: float = raw_data.distance_meters
    coins_collected: Union[int, float] = raw_data.coins_collected
    xp_earned: Union[int, float] = raw_data.xp_earned
    run_duration_seconds: Union[int, float] = raw_data.run_duration_seconds
    power_ups_used: Union[int, float] = raw_data.power_ups_used
    survival_meter_final: float = raw_data.survival_meter_final
    is_ghost_replay_available: Union[int, float] = raw_data.is_ghost_replay_available
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "score": score,
        "player_id": player_id,
        "xp_earned": xp_earned,
        "character_id": character_id,
        "created_at_dt": created_at_dt,
        "power_ups_used": power_ups_used,
        "coins_collected": coins_collected,
        "distance_meters": distance_meters,
        "run_duration_seconds": run_duration_seconds,
        "survival_meter_final": survival_meter_final,
        "world_environment_id": world_environment_id,
        "is_ghost_replay_available": is_ghost_replay_available,
    }
    new_run_sessions = models.RunSessions(**record_to_be_added)
    db.add(new_run_sessions)
    db.commit()
    db.refresh(new_run_sessions)
    run_sessions_inserted_record = new_run_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"run_sessions_inserted_record": run_sessions_inserted_record},
    }
    return res


async def put_run_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRunSessionsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    character_id: Union[int, float] = raw_data.character_id
    world_environment_id: Union[int, float] = raw_data.world_environment_id
    score: Union[int, float] = raw_data.score
    distance_meters: float = raw_data.distance_meters
    coins_collected: Union[int, float] = raw_data.coins_collected
    xp_earned: Union[int, float] = raw_data.xp_earned
    run_duration_seconds: Union[int, float] = raw_data.run_duration_seconds
    power_ups_used: Union[int, float] = raw_data.power_ups_used
    survival_meter_final: float = raw_data.survival_meter_final
    is_ghost_replay_available: Union[int, float] = raw_data.is_ghost_replay_available
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RunSessions)
    query = query.filter(and_(models.RunSessions.id == id))
    run_sessions_edited_record = query.first()

    if run_sessions_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "player_id": player_id,
            "xp_earned": xp_earned,
            "character_id": character_id,
            "created_at_dt": created_at_dt,
            "power_ups_used": power_ups_used,
            "coins_collected": coins_collected,
            "distance_meters": distance_meters,
            "run_duration_seconds": run_duration_seconds,
            "survival_meter_final": survival_meter_final,
            "world_environment_id": world_environment_id,
            "is_ghost_replay_available": is_ghost_replay_available,
        }.items():
            setattr(run_sessions_edited_record, key, value)

        db.commit()

        db.refresh(run_sessions_edited_record)

        run_sessions_edited_record = (
            run_sessions_edited_record.to_dict()
            if hasattr(run_sessions_edited_record, "to_dict")
            else vars(run_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"run_sessions_edited_record": run_sessions_edited_record},
    }
    return res


async def delete_run_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RunSessions)
    query = query.filter(and_(models.RunSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        run_sessions_deleted = record_to_delete.to_dict()
    else:
        run_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"run_sessions_deleted": run_sessions_deleted},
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
