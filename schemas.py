from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Battles(BaseModel):
    game_id: int
    attacker_id: int
    defender_id: int
    attack_card_id: Optional[Union[int, float]]=None
    defend_card_id: Optional[Union[int, float]]=None
    attack_troops: Optional[Union[int, float]]=None
    defend_troops: Optional[Union[int, float]]=None
    rounds_data: Optional[str]=None
    outcome: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadBattles(BaseModel):
    game_id: int
    attacker_id: int
    defender_id: int
    attack_card_id: Optional[Union[int, float]]=None
    defend_card_id: Optional[Union[int, float]]=None
    attack_troops: Optional[Union[int, float]]=None
    defend_troops: Optional[Union[int, float]]=None
    rounds_data: Optional[str]=None
    outcome: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Cards(BaseModel):
    game_id: int
    owner_player_id: Optional[Union[int, float]]=None
    card_type: str
    card_name: str
    region_id: Optional[Union[int, float]]=None
    location: str
    face_up: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCards(BaseModel):
    game_id: int
    owner_player_id: Optional[Union[int, float]]=None
    card_type: str
    card_name: str
    region_id: Optional[Union[int, float]]=None
    location: str
    face_up: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameLogs(BaseModel):
    game_id: int
    event_type: str
    message: str
    actor_player_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadGameLogs(BaseModel):
    game_id: int
    event_type: str
    message: str
    actor_player_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameRegionStates(BaseModel):
    game_id: int
    region_id: int
    coin_awarded: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadGameRegionStates(BaseModel):
    game_id: int
    region_id: int
    coin_awarded: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Games(BaseModel):
    room_code: str
    status: str
    phase: str
    current_turn_player_id: Optional[Union[int, float]]=None
    winner_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadGames(BaseModel):
    room_code: str
    status: str
    phase: str
    current_turn_player_id: Optional[Union[int, float]]=None
    winner_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Players(BaseModel):
    game_id: int
    user_id: Optional[Union[int, float]]=None
    nickname: str
    coins: Optional[Union[int, float]]=None
    turn_order: Optional[Union[int, float]]=None
    is_host: Optional[Union[int, float]]=None
    connection_status: Optional[str]=None
    socket_id: Optional[str]=None
    region_card_count: Optional[Union[int, float]]=None
    tactics_card_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlayers(BaseModel):
    game_id: int
    user_id: Optional[Union[int, float]]=None
    nickname: str
    coins: Optional[Union[int, float]]=None
    turn_order: Optional[Union[int, float]]=None
    is_host: Optional[Union[int, float]]=None
    connection_status: Optional[str]=None
    socket_id: Optional[str]=None
    region_card_count: Optional[Union[int, float]]=None
    tactics_card_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Regions(BaseModel):
    region_name: str
    domination_threshold: int
    map_color: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadRegions(BaseModel):
    region_name: str
    domination_threshold: int
    map_color: Optional[str]=None
    created_at_dt: Optional[Any]=None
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




class PostGameLogs(BaseModel):
    game_id: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=50)
    message: str = Field(..., max_length=100)
    actor_player_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    game_id: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=50)
    message: str = Field(..., max_length=100)
    actor_player_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBattles(BaseModel):
    game_id: Union[int, float] = Field(...)
    attacker_id: Union[int, float] = Field(...)
    defender_id: Union[int, float] = Field(...)
    attack_card_id: Optional[Union[int, float]]=None
    defend_card_id: Optional[Union[int, float]]=None
    attack_troops: Optional[Union[int, float]]=None
    defend_troops: Optional[Union[int, float]]=None
    rounds_data: Optional[str]=None
    outcome: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBattlesId(BaseModel):
    id: str = Field(..., max_length=100)
    game_id: Union[int, float] = Field(...)
    attacker_id: Union[int, float] = Field(...)
    defender_id: Union[int, float] = Field(...)
    attack_card_id: Optional[Union[int, float]]=None
    defend_card_id: Optional[Union[int, float]]=None
    attack_troops: Optional[Union[int, float]]=None
    defend_troops: Optional[Union[int, float]]=None
    rounds_data: Optional[str]=None
    outcome: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCards(BaseModel):
    game_id: Union[int, float] = Field(...)
    owner_player_id: Optional[Union[int, float]]=None
    card_type: str = Field(..., max_length=20)
    card_name: str = Field(..., max_length=100)
    region_id: Optional[Union[int, float]]=None
    location: str = Field(..., max_length=20)
    face_up: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCardsId(BaseModel):
    id: str = Field(..., max_length=100)
    game_id: Union[int, float] = Field(...)
    owner_player_id: Optional[Union[int, float]]=None
    card_type: str = Field(..., max_length=20)
    card_name: str = Field(..., max_length=100)
    region_id: Optional[Union[int, float]]=None
    location: str = Field(..., max_length=20)
    face_up: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGames(BaseModel):
    room_code: str = Field(..., max_length=10)
    status: str = Field(..., max_length=20)
    phase: str = Field(..., max_length=20)
    current_turn_player_id: Optional[Union[int, float]]=None
    winner_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGamesId(BaseModel):
    id: str = Field(..., max_length=100)
    room_code: str = Field(..., max_length=10)
    status: str = Field(..., max_length=20)
    phase: str = Field(..., max_length=20)
    current_turn_player_id: Optional[Union[int, float]]=None
    winner_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayers(BaseModel):
    game_id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    nickname: str = Field(..., max_length=50)
    coins: Optional[Union[int, float]]=None
    turn_order: Optional[Union[int, float]]=None
    is_host: Optional[Union[int, float]]=None
    connection_status: Optional[str]=None
    socket_id: Optional[str]=None
    region_card_count: Optional[Union[int, float]]=None
    tactics_card_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayersId(BaseModel):
    id: str = Field(..., max_length=100)
    game_id: Union[int, float] = Field(...)
    user_id: Optional[Union[int, float]]=None
    nickname: str = Field(..., max_length=50)
    coins: Optional[Union[int, float]]=None
    turn_order: Optional[Union[int, float]]=None
    is_host: Optional[Union[int, float]]=None
    connection_status: Optional[str]=None
    socket_id: Optional[str]=None
    region_card_count: Optional[Union[int, float]]=None
    tactics_card_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGameRegionStates(BaseModel):
    game_id: Union[int, float] = Field(...)
    region_id: Union[int, float] = Field(...)
    coin_awarded: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameRegionStatesId(BaseModel):
    id: str = Field(..., max_length=100)
    game_id: Union[int, float] = Field(...)
    region_id: Union[int, float] = Field(...)
    coin_awarded: Optional[Union[int, float]]=None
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



class PostRegions(BaseModel):
    region_name: str = Field(..., max_length=100)
    domination_threshold: Union[int, float] = Field(...)
    map_color: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRegionsId(BaseModel):
    id: str = Field(..., max_length=100)
    region_name: str = Field(..., max_length=100)
    domination_threshold: Union[int, float] = Field(...)
    map_color: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetGameLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBattlesIdQueryParams(BaseModel):
    """Query parameter validation for get_battles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCardsIdQueryParams(BaseModel):
    """Query parameter validation for get_cards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGamesIdQueryParams(BaseModel):
    """Query parameter validation for get_games_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayersIdQueryParams(BaseModel):
    """Query parameter validation for get_players_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGameRegionStatesIdQueryParams(BaseModel):
    """Query parameter validation for get_game_region_states_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRegionsIdQueryParams(BaseModel):
    """Query parameter validation for get_regions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRegionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_regions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCardsIdQueryParams(BaseModel):
    """Query parameter validation for delete_cards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameRegionStatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_region_states_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBattlesIdQueryParams(BaseModel):
    """Query parameter validation for delete_battles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayersIdQueryParams(BaseModel):
    """Query parameter validation for delete_players_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGamesIdQueryParams(BaseModel):
    """Query parameter validation for delete_games_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
