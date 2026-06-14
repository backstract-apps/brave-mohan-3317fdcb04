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




class AchievementBadges(Base):
    __tablename__ = "achievement_badges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    badge_name = Column(String)
    description = Column(String, nullable=True)
    badge_icon_url = Column(String, nullable=True)
    criteria_type = Column(String)
    criteria_value = Column(Integer)
    reward_coins = Column(Integer)
    reward_xp = Column(Integer)


class AdminAuditLogs(Base):
    __tablename__ = "admin_audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    admin_user_id = Column(Integer)
    action_type = Column(String)
    target_entity = Column(String, nullable=True)
    target_entity_id = Column(Integer, nullable=True)
    action_detail = Column(String, nullable=True)
    performed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BattlePassRewards(Base):
    __tablename__ = "battle_pass_rewards"

    id = Column(Integer, primary_key=True, autoincrement=True)
    season_id = Column(Integer)
    tier = Column(Integer)
    is_premium_track = Column(Integer)
    reward_type = Column(String)
    reward_value = Column(Integer, nullable=True)
    cosmetic_item_id = Column(Integer, nullable=True)
    description = Column(String, nullable=True)


class BattlePassSeasons(Base):
    __tablename__ = "battle_pass_seasons"

    id = Column(Integer, primary_key=True, autoincrement=True)
    season_name = Column(String)
    season_tag = Column(String)
    total_tiers = Column(Integer)
    premium_cost_gems = Column(Integer)
    start_date = Column(String)
    end_date = Column(String)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CharacterSkins(Base):
    __tablename__ = "character_skins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    character_id = Column(Integer)
    skin_name = Column(String)
    description = Column(String, nullable=True)
    cost_coins = Column(Integer)
    cost_gems = Column(Integer)
    rarity_tier = Column(String)
    is_premium = Column(Integer)
    preview_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Characters(Base):
    __tablename__ = "characters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    passive_ability = Column(String)
    active_ability = Column(String)
    unlock_cost_coins = Column(Integer)
    unlock_cost_gems = Column(Integer)
    is_premium = Column(Integer)
    rarity_tier = Column(String)


class CompanionPets(Base):
    __tablename__ = "companion_pets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pet_name = Column(String)
    description = Column(String, nullable=True)
    passive_bonus = Column(String, nullable=True)
    cost_coins = Column(Integer)
    cost_gems = Column(Integer)
    rarity_tier = Column(String)
    preview_url = Column(String, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DailyMissions(Base):
    __tablename__ = "daily_missions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    description = Column(String)
    mission_type = Column(String)
    target_value = Column(Integer)
    reward_coins = Column(Integer)
    reward_xp = Column(Integer)
    is_active = Column(Integer)
    valid_date = Column(String)


class LeaderboardEntries(Base):
    __tablename__ = "leaderboard_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    run_session_id = Column(Integer)
    leaderboard_type = Column(String)
    rank_position = Column(Integer)
    high_score = Column(Integer)
    season_tag = Column(String, nullable=True)
    recorded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerBadges(Base):
    __tablename__ = "player_badges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    badge_id = Column(Integer)
    earned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerBans(Base):
    __tablename__ = "player_bans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    banned_by_admin_id = Column(Integer)
    reason = Column(String)
    is_active = Column(Integer)
    banned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerBattlePass(Base):
    __tablename__ = "player_battle_pass"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    season_id = Column(Integer)
    is_premium = Column(Integer)
    current_tier = Column(Integer)
    purchased_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerCharacters(Base):
    __tablename__ = "player_characters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    character_id = Column(Integer)
    is_unlocked = Column(Integer)
    is_selected = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerFriends(Base):
    __tablename__ = "player_friends"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    friend_player_id = Column(Integer)
    status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerMissionProgress(Base):
    __tablename__ = "player_mission_progress"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    mission_id = Column(Integer)
    current_value = Column(Integer)
    is_completed = Column(Integer)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerPets(Base):
    __tablename__ = "player_pets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    pet_id = Column(Integer)
    is_equipped = Column(Integer)
    acquired_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerPowerUps(Base):
    __tablename__ = "player_power_ups"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    power_up_id = Column(Integer)
    upgrade_level = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerSkins(Base):
    __tablename__ = "player_skins"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    skin_id = Column(Integer)
    is_equipped = Column(Integer)
    acquired_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerStorePurchases(Base):
    __tablename__ = "player_store_purchases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    store_item_id = Column(Integer)
    purchase_price_coins = Column(Integer)
    purchase_price_gems = Column(Integer)
    purchased_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerTrailEffects(Base):
    __tablename__ = "player_trail_effects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    trail_effect_id = Column(Integer)
    is_equipped = Column(Integer)
    acquired_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Players(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    username = Column(String)
    avatar_url = Column(String, nullable=True)
    total_coins = Column(Integer)
    shadow_gems = Column(Integer)
    current_xp = Column(Integer)
    player_rank = Column(Integer)
    battle_pass_tier = Column(Integer)
    battle_pass_is_premium = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PowerUps(Base):
    __tablename__ = "power_ups"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    effect_type = Column(String)
    base_duration_seconds = Column(Integer)
    upgrade_cost_coins = Column(Integer)
    max_upgrade_level = Column(Integer)


class RunSessions(Base):
    __tablename__ = "run_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    character_id = Column(Integer)
    world_environment_id = Column(Integer)
    score = Column(Integer)
    distance_meters = Column(Float)
    coins_collected = Column(Integer)
    xp_earned = Column(Integer)
    run_duration_seconds = Column(Integer)
    power_ups_used = Column(Integer)
    survival_meter_final = Column(Float)
    is_ghost_replay_available = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StoreItems(Base):
    __tablename__ = "store_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    item_name = Column(String)
    item_type = Column(String)
    description = Column(String, nullable=True)
    cost_coins = Column(Integer)
    cost_gems = Column(Integer)
    is_limited_time = Column(Integer)
    available_from_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    available_until_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    preview_url = Column(String, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TrailEffects(Base):
    __tablename__ = "trail_effects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    effect_name = Column(String)
    description = Column(String, nullable=True)
    cost_coins = Column(Integer)
    cost_gems = Column(Integer)
    rarity_tier = Column(String)
    preview_url = Column(String, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WorldEnvironments(Base):
    __tablename__ = "world_environments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    env_key = Column(String)
    display_name = Column(String)
    description = Column(String, nullable=True)
    unlock_rank_required = Column(Integer)
    ambient_music_url = Column(String, nullable=True)
    thumbnail_url = Column(String, nullable=True)
    is_active = Column(Integer)


