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


async def get_game_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.GameLogs)

    game_logs_all = query.all()
    game_logs_all = (
        [new_data.to_dict() for new_data in game_logs_all]
        if game_logs_all
        else game_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_logs_all": game_logs_all},
    }
    return res


async def get_game_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameLogs)
    query = query.filter(and_(models.GameLogs.id == id))

    game_logs_one = query.first()

    game_logs_one = (
        (
            game_logs_one.to_dict()
            if hasattr(game_logs_one, "to_dict")
            else vars(game_logs_one)
        )
        if game_logs_one
        else game_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_logs_one": game_logs_one},
    }
    return res


async def post_game_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameLogs,
):
    game_id: Union[int, float] = raw_data.game_id
    event_type: str = raw_data.event_type
    message: str = raw_data.message
    actor_player_id: Union[int, float] = raw_data.actor_player_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "game_id": game_id,
        "message": message,
        "event_type": event_type,
        "created_at_dt": created_at_dt,
        "actor_player_id": actor_player_id,
    }
    new_game_logs = models.GameLogs(**record_to_be_added)
    db.add(new_game_logs)
    db.commit()
    db.refresh(new_game_logs)
    game_logs_inserted_record = new_game_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_logs_inserted_record": game_logs_inserted_record},
    }
    return res


async def put_game_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameLogsId,
):
    id: str = raw_data.id
    game_id: Union[int, float] = raw_data.game_id
    event_type: str = raw_data.event_type
    message: str = raw_data.message
    actor_player_id: Union[int, float] = raw_data.actor_player_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GameLogs)
    query = query.filter(and_(models.GameLogs.id == id))
    game_logs_edited_record = query.first()

    if game_logs_edited_record:
        for key, value in {
            "id": id,
            "game_id": game_id,
            "message": message,
            "event_type": event_type,
            "created_at_dt": created_at_dt,
            "actor_player_id": actor_player_id,
        }.items():
            setattr(game_logs_edited_record, key, value)

        db.commit()

        db.refresh(game_logs_edited_record)

        game_logs_edited_record = (
            game_logs_edited_record.to_dict()
            if hasattr(game_logs_edited_record, "to_dict")
            else vars(game_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_logs_edited_record": game_logs_edited_record},
    }
    return res


async def get_battles(
    request: Request,
    db: Session,
):

    query = db.query(models.Battles)

    battles_all = query.all()
    battles_all = (
        [new_data.to_dict() for new_data in battles_all] if battles_all else battles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battles_all": battles_all},
    }
    return res


async def get_battles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Battles)
    query = query.filter(and_(models.Battles.id == id))

    battles_one = query.first()

    battles_one = (
        (
            battles_one.to_dict()
            if hasattr(battles_one, "to_dict")
            else vars(battles_one)
        )
        if battles_one
        else battles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battles_one": battles_one},
    }
    return res


async def post_battles(
    request: Request,
    db: Session,
    raw_data: schemas.PostBattles,
):
    game_id: Union[int, float] = raw_data.game_id
    attacker_id: Union[int, float] = raw_data.attacker_id
    defender_id: Union[int, float] = raw_data.defender_id
    attack_card_id: Union[int, float] = raw_data.attack_card_id
    defend_card_id: Union[int, float] = raw_data.defend_card_id
    attack_troops: Union[int, float] = raw_data.attack_troops
    defend_troops: Union[int, float] = raw_data.defend_troops
    rounds_data: str = raw_data.rounds_data
    outcome: str = raw_data.outcome
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "game_id": game_id,
        "outcome": outcome,
        "attacker_id": attacker_id,
        "defender_id": defender_id,
        "rounds_data": rounds_data,
        "attack_troops": attack_troops,
        "created_at_dt": created_at_dt,
        "defend_troops": defend_troops,
        "attack_card_id": attack_card_id,
        "defend_card_id": defend_card_id,
    }
    new_battles = models.Battles(**record_to_be_added)
    db.add(new_battles)
    db.commit()
    db.refresh(new_battles)
    battles_inserted_record = new_battles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battles_inserted_record": battles_inserted_record},
    }
    return res


async def put_battles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBattlesId,
):
    id: str = raw_data.id
    game_id: Union[int, float] = raw_data.game_id
    attacker_id: Union[int, float] = raw_data.attacker_id
    defender_id: Union[int, float] = raw_data.defender_id
    attack_card_id: Union[int, float] = raw_data.attack_card_id
    defend_card_id: Union[int, float] = raw_data.defend_card_id
    attack_troops: Union[int, float] = raw_data.attack_troops
    defend_troops: Union[int, float] = raw_data.defend_troops
    rounds_data: str = raw_data.rounds_data
    outcome: str = raw_data.outcome
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Battles)
    query = query.filter(and_(models.Battles.id == id))
    battles_edited_record = query.first()

    if battles_edited_record:
        for key, value in {
            "id": id,
            "game_id": game_id,
            "outcome": outcome,
            "attacker_id": attacker_id,
            "defender_id": defender_id,
            "rounds_data": rounds_data,
            "attack_troops": attack_troops,
            "created_at_dt": created_at_dt,
            "defend_troops": defend_troops,
            "attack_card_id": attack_card_id,
            "defend_card_id": defend_card_id,
        }.items():
            setattr(battles_edited_record, key, value)

        db.commit()

        db.refresh(battles_edited_record)

        battles_edited_record = (
            battles_edited_record.to_dict()
            if hasattr(battles_edited_record, "to_dict")
            else vars(battles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battles_edited_record": battles_edited_record},
    }
    return res


async def get_cards(
    request: Request,
    db: Session,
):

    query = db.query(models.Cards)

    cards_all = query.all()
    cards_all = (
        [new_data.to_dict() for new_data in cards_all] if cards_all else cards_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cards_all": cards_all},
    }
    return res


async def get_cards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Cards)
    query = query.filter(and_(models.Cards.id == id))

    cards_one = query.first()

    cards_one = (
        (cards_one.to_dict() if hasattr(cards_one, "to_dict") else vars(cards_one))
        if cards_one
        else cards_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cards_one": cards_one},
    }
    return res


async def post_cards(
    request: Request,
    db: Session,
    raw_data: schemas.PostCards,
):
    game_id: Union[int, float] = raw_data.game_id
    owner_player_id: Union[int, float] = raw_data.owner_player_id
    card_type: str = raw_data.card_type
    card_name: str = raw_data.card_name
    region_id: Union[int, float] = raw_data.region_id
    location: str = raw_data.location
    face_up: Union[int, float] = raw_data.face_up
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "face_up": face_up,
        "game_id": game_id,
        "location": location,
        "card_name": card_name,
        "card_type": card_type,
        "region_id": region_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "owner_player_id": owner_player_id,
    }
    new_cards = models.Cards(**record_to_be_added)
    db.add(new_cards)
    db.commit()
    db.refresh(new_cards)
    cards_inserted_record = new_cards.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cards_inserted_record": cards_inserted_record},
    }
    return res


async def put_cards_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCardsId,
):
    id: str = raw_data.id
    game_id: Union[int, float] = raw_data.game_id
    owner_player_id: Union[int, float] = raw_data.owner_player_id
    card_type: str = raw_data.card_type
    card_name: str = raw_data.card_name
    region_id: Union[int, float] = raw_data.region_id
    location: str = raw_data.location
    face_up: Union[int, float] = raw_data.face_up
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Cards)
    query = query.filter(and_(models.Cards.id == id))
    cards_edited_record = query.first()

    if cards_edited_record:
        for key, value in {
            "id": id,
            "face_up": face_up,
            "game_id": game_id,
            "location": location,
            "card_name": card_name,
            "card_type": card_type,
            "region_id": region_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "owner_player_id": owner_player_id,
        }.items():
            setattr(cards_edited_record, key, value)

        db.commit()

        db.refresh(cards_edited_record)

        cards_edited_record = (
            cards_edited_record.to_dict()
            if hasattr(cards_edited_record, "to_dict")
            else vars(cards_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cards_edited_record": cards_edited_record},
    }
    return res


async def get_games(
    request: Request,
    db: Session,
):

    query = db.query(models.Games)

    games_all = query.all()
    games_all = (
        [new_data.to_dict() for new_data in games_all] if games_all else games_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_all": games_all},
    }
    return res


async def get_games_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Games)
    query = query.filter(and_(models.Games.id == id))

    games_one = query.first()

    games_one = (
        (games_one.to_dict() if hasattr(games_one, "to_dict") else vars(games_one))
        if games_one
        else games_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_one": games_one},
    }
    return res


async def post_games(
    request: Request,
    db: Session,
    raw_data: schemas.PostGames,
):
    room_code: str = raw_data.room_code
    status: str = raw_data.status
    phase: str = raw_data.phase
    current_turn_player_id: Union[int, float] = raw_data.current_turn_player_id
    winner_id: Union[int, float] = raw_data.winner_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "phase": phase,
        "status": status,
        "room_code": room_code,
        "winner_id": winner_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "current_turn_player_id": current_turn_player_id,
    }
    new_games = models.Games(**record_to_be_added)
    db.add(new_games)
    db.commit()
    db.refresh(new_games)
    games_inserted_record = new_games.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_inserted_record": games_inserted_record},
    }
    return res


async def put_games_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGamesId,
):
    id: str = raw_data.id
    room_code: str = raw_data.room_code
    status: str = raw_data.status
    phase: str = raw_data.phase
    current_turn_player_id: Union[int, float] = raw_data.current_turn_player_id
    winner_id: Union[int, float] = raw_data.winner_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Games)
    query = query.filter(and_(models.Games.id == id))
    games_edited_record = query.first()

    if games_edited_record:
        for key, value in {
            "id": id,
            "phase": phase,
            "status": status,
            "room_code": room_code,
            "winner_id": winner_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "current_turn_player_id": current_turn_player_id,
        }.items():
            setattr(games_edited_record, key, value)

        db.commit()

        db.refresh(games_edited_record)

        games_edited_record = (
            games_edited_record.to_dict()
            if hasattr(games_edited_record, "to_dict")
            else vars(games_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_edited_record": games_edited_record},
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
    game_id: Union[int, float] = raw_data.game_id
    user_id: Union[int, float] = raw_data.user_id
    nickname: str = raw_data.nickname
    coins: Union[int, float] = raw_data.coins
    turn_order: Union[int, float] = raw_data.turn_order
    is_host: Union[int, float] = raw_data.is_host
    connection_status: str = raw_data.connection_status
    socket_id: str = raw_data.socket_id
    region_card_count: Union[int, float] = raw_data.region_card_count
    tactics_card_count: Union[int, float] = raw_data.tactics_card_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "coins": coins,
        "game_id": game_id,
        "is_host": is_host,
        "user_id": user_id,
        "nickname": nickname,
        "socket_id": socket_id,
        "turn_order": turn_order,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "connection_status": connection_status,
        "region_card_count": region_card_count,
        "tactics_card_count": tactics_card_count,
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


async def put_players_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayersId,
):
    id: str = raw_data.id
    game_id: Union[int, float] = raw_data.game_id
    user_id: Union[int, float] = raw_data.user_id
    nickname: str = raw_data.nickname
    coins: Union[int, float] = raw_data.coins
    turn_order: Union[int, float] = raw_data.turn_order
    is_host: Union[int, float] = raw_data.is_host
    connection_status: str = raw_data.connection_status
    socket_id: str = raw_data.socket_id
    region_card_count: Union[int, float] = raw_data.region_card_count
    tactics_card_count: Union[int, float] = raw_data.tactics_card_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Players)
    query = query.filter(and_(models.Players.id == id))
    players_edited_record = query.first()

    if players_edited_record:
        for key, value in {
            "id": id,
            "coins": coins,
            "game_id": game_id,
            "is_host": is_host,
            "user_id": user_id,
            "nickname": nickname,
            "socket_id": socket_id,
            "turn_order": turn_order,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "connection_status": connection_status,
            "region_card_count": region_card_count,
            "tactics_card_count": tactics_card_count,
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


async def get_game_region_states(
    request: Request,
    db: Session,
):

    query = db.query(models.GameRegionStates)

    game_region_states_all = query.all()
    game_region_states_all = (
        [new_data.to_dict() for new_data in game_region_states_all]
        if game_region_states_all
        else game_region_states_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_region_states_all": game_region_states_all},
    }
    return res


async def get_game_region_states_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameRegionStates)
    query = query.filter(and_(models.GameRegionStates.id == id))

    game_region_states_one = query.first()

    game_region_states_one = (
        (
            game_region_states_one.to_dict()
            if hasattr(game_region_states_one, "to_dict")
            else vars(game_region_states_one)
        )
        if game_region_states_one
        else game_region_states_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_region_states_one": game_region_states_one},
    }
    return res


async def post_game_region_states(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameRegionStates,
):
    game_id: Union[int, float] = raw_data.game_id
    region_id: Union[int, float] = raw_data.region_id
    coin_awarded: Union[int, float] = raw_data.coin_awarded
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "game_id": game_id,
        "region_id": region_id,
        "coin_awarded": coin_awarded,
        "created_at_dt": created_at_dt,
    }
    new_game_region_states = models.GameRegionStates(**record_to_be_added)
    db.add(new_game_region_states)
    db.commit()
    db.refresh(new_game_region_states)
    game_region_states_inserted_record = new_game_region_states.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "game_region_states_inserted_record": game_region_states_inserted_record
        },
    }
    return res


async def put_game_region_states_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameRegionStatesId,
):
    id: str = raw_data.id
    game_id: Union[int, float] = raw_data.game_id
    region_id: Union[int, float] = raw_data.region_id
    coin_awarded: Union[int, float] = raw_data.coin_awarded
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GameRegionStates)
    query = query.filter(and_(models.GameRegionStates.id == id))
    game_region_states_edited_record = query.first()

    if game_region_states_edited_record:
        for key, value in {
            "id": id,
            "game_id": game_id,
            "region_id": region_id,
            "coin_awarded": coin_awarded,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(game_region_states_edited_record, key, value)

        db.commit()

        db.refresh(game_region_states_edited_record)

        game_region_states_edited_record = (
            game_region_states_edited_record.to_dict()
            if hasattr(game_region_states_edited_record, "to_dict")
            else vars(game_region_states_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_region_states_edited_record": game_region_states_edited_record},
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


async def get_regions(
    request: Request,
    db: Session,
):

    query = db.query(models.Regions)

    regions_all = query.all()
    regions_all = (
        [new_data.to_dict() for new_data in regions_all] if regions_all else regions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"regions_all": regions_all},
    }
    return res


async def get_regions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Regions)
    query = query.filter(and_(models.Regions.id == id))

    regions_one = query.first()

    regions_one = (
        (
            regions_one.to_dict()
            if hasattr(regions_one, "to_dict")
            else vars(regions_one)
        )
        if regions_one
        else regions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"regions_one": regions_one},
    }
    return res


async def post_regions(
    request: Request,
    db: Session,
    raw_data: schemas.PostRegions,
):
    region_name: str = raw_data.region_name
    domination_threshold: Union[int, float] = raw_data.domination_threshold
    map_color: str = raw_data.map_color
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "map_color": map_color,
        "region_name": region_name,
        "created_at_dt": created_at_dt,
        "domination_threshold": domination_threshold,
    }
    new_regions = models.Regions(**record_to_be_added)
    db.add(new_regions)
    db.commit()
    db.refresh(new_regions)
    regions_inserted_record = new_regions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"regions_inserted_record": regions_inserted_record},
    }
    return res


async def put_regions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRegionsId,
):
    id: str = raw_data.id
    region_name: str = raw_data.region_name
    domination_threshold: Union[int, float] = raw_data.domination_threshold
    map_color: str = raw_data.map_color
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Regions)
    query = query.filter(and_(models.Regions.id == id))
    regions_edited_record = query.first()

    if regions_edited_record:
        for key, value in {
            "id": id,
            "map_color": map_color,
            "region_name": region_name,
            "created_at_dt": created_at_dt,
            "domination_threshold": domination_threshold,
        }.items():
            setattr(regions_edited_record, key, value)

        db.commit()

        db.refresh(regions_edited_record)

        regions_edited_record = (
            regions_edited_record.to_dict()
            if hasattr(regions_edited_record, "to_dict")
            else vars(regions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"regions_edited_record": regions_edited_record},
    }
    return res


async def delete_regions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Regions)
    query = query.filter(and_(models.Regions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        regions_deleted = record_to_delete.to_dict()
    else:
        regions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"regions_deleted": regions_deleted},
    }
    return res


async def delete_cards_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Cards)
    query = query.filter(and_(models.Cards.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cards_deleted = record_to_delete.to_dict()
    else:
        cards_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cards_deleted": cards_deleted},
    }
    return res


async def delete_game_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameLogs)
    query = query.filter(and_(models.GameLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_logs_deleted = record_to_delete.to_dict()
    else:
        game_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_logs_deleted": game_logs_deleted},
    }
    return res


async def delete_game_region_states_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameRegionStates)
    query = query.filter(and_(models.GameRegionStates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_region_states_deleted = record_to_delete.to_dict()
    else:
        game_region_states_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_region_states_deleted": game_region_states_deleted},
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

    secret_key = """HPsPfliZ-mldJ30RCi36W5i3S1-B0mPkntG-rEweBTE="""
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


async def delete_battles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Battles)
    query = query.filter(and_(models.Battles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        battles_deleted = record_to_delete.to_dict()
    else:
        battles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"battles_deleted": battles_deleted},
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


async def delete_games_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Games)
    query = query.filter(and_(models.Games.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        games_deleted = record_to_delete.to_dict()
    else:
        games_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_deleted": games_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJheXVzaC5zb3RpQG1heXNvbi5kZXYiLCAidXNlcl9pZCI6ICJhMWE5YmEwMzcwZTA0ZmM5OTg0YzRlYzYxMzljYWIxMCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEyIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIxIiwgInVzZXJfbmFtZSI6ICJhMWE5YmEwMzcwZTA0ZmM5OTg0YzRlYzYxMzljYWIxMCIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MjUwMDA5NywgImV4cGlyeV90aW1lIjogMTc4MjUwMDA5N335BRKLZ2MjZEicztS9y1YAucJ5uBScUEUocBBH2kyK6zOLv3tqQ5KVpRn43rG2Y_viMydrbWSYXtMbg0U1QKAE",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_65c808c00e514d6aa60c884563e2e7a5",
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

    secret_key = """HPsPfliZ-mldJ30RCi36W5i3S1-B0mPkntG-rEweBTE="""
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
            """HPsPfliZ-mldJ30RCi36W5i3S1-B0mPkntG-rEweBTE=""",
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
