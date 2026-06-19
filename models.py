from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Battles(Base):
    __tablename__ = "battles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    game_id = Column(Integer)
    attacker_id = Column(Integer)
    defender_id = Column(Integer)
    attack_card_id = Column(Integer, nullable=True)
    defend_card_id = Column(Integer, nullable=True)
    attack_troops = Column(Integer, nullable=True)
    defend_troops = Column(Integer, nullable=True)
    rounds_data = Column(String, nullable=True)
    outcome = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Cards(Base):
    __tablename__ = "cards"

    id = Column(Integer, primary_key=True, autoincrement=True)
    game_id = Column(Integer)
    owner_player_id = Column(Integer, nullable=True)
    card_type = Column(String)
    card_name = Column(String)
    region_id = Column(Integer, nullable=True)
    location = Column(String)
    face_up = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GameLogs(Base):
    __tablename__ = "game_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    game_id = Column(Integer)
    event_type = Column(String)
    message = Column(String)
    actor_player_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GameRegionStates(Base):
    __tablename__ = "game_region_states"

    id = Column(Integer, primary_key=True, autoincrement=True)
    game_id = Column(Integer)
    region_id = Column(Integer)
    coin_awarded = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Games(Base):
    __tablename__ = "games"

    id = Column(Integer, primary_key=True, autoincrement=True)
    room_code = Column(String)
    status = Column(String)
    phase = Column(String)
    current_turn_player_id = Column(Integer, nullable=True)
    winner_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Players(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, autoincrement=True)
    game_id = Column(Integer)
    user_id = Column(Integer, nullable=True)
    nickname = Column(String)
    coins = Column(Integer, nullable=True)
    turn_order = Column(Integer, nullable=True)
    is_host = Column(Integer, nullable=True)
    connection_status = Column(String, nullable=True)
    socket_id = Column(String, nullable=True)
    region_card_count = Column(Integer, nullable=True)
    tactics_card_count = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Regions(Base):
    __tablename__ = "regions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    region_name = Column(String)
    domination_threshold = Column(Integer)
    map_color = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


