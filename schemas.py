from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AchievementBadges(BaseModel):
    badge_name: str
    description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    criteria_type: str
    criteria_value: int
    reward_coins: int
    reward_xp: int


class ReadAchievementBadges(BaseModel):
    badge_name: str
    description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    criteria_type: str
    criteria_value: int
    reward_coins: int
    reward_xp: int
    class Config:
        from_attributes = True


class AdminAuditLogs(BaseModel):
    admin_user_id: int
    action_type: str
    target_entity: Optional[str]=None
    target_entity_id: Optional[Union[int, float]]=None
    action_detail: Optional[str]=None
    performed_at_dt: Optional[Any]=None


class ReadAdminAuditLogs(BaseModel):
    admin_user_id: int
    action_type: str
    target_entity: Optional[str]=None
    target_entity_id: Optional[Union[int, float]]=None
    action_detail: Optional[str]=None
    performed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BattlePassRewards(BaseModel):
    season_id: int
    tier: int
    is_premium_track: int
    reward_type: str
    reward_value: Optional[Union[int, float]]=None
    cosmetic_item_id: Optional[Union[int, float]]=None
    description: Optional[str]=None


class ReadBattlePassRewards(BaseModel):
    season_id: int
    tier: int
    is_premium_track: int
    reward_type: str
    reward_value: Optional[Union[int, float]]=None
    cosmetic_item_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    class Config:
        from_attributes = True


class BattlePassSeasons(BaseModel):
    season_name: str
    season_tag: str
    total_tiers: int
    premium_cost_gems: int
    start_date: str
    end_date: str
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadBattlePassSeasons(BaseModel):
    season_name: str
    season_tag: str
    total_tiers: int
    premium_cost_gems: int
    start_date: str
    end_date: str
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CharacterSkins(BaseModel):
    character_id: int
    skin_name: str
    description: Optional[str]=None
    cost_coins: int
    cost_gems: int
    rarity_tier: str
    is_premium: int
    preview_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCharacterSkins(BaseModel):
    character_id: int
    skin_name: str
    description: Optional[str]=None
    cost_coins: int
    cost_gems: int
    rarity_tier: str
    is_premium: int
    preview_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Characters(BaseModel):
    name: str
    description: Optional[str]=None
    passive_ability: str
    active_ability: str
    unlock_cost_coins: int
    unlock_cost_gems: int
    is_premium: int
    rarity_tier: str


class ReadCharacters(BaseModel):
    name: str
    description: Optional[str]=None
    passive_ability: str
    active_ability: str
    unlock_cost_coins: int
    unlock_cost_gems: int
    is_premium: int
    rarity_tier: str
    class Config:
        from_attributes = True


class CompanionPets(BaseModel):
    pet_name: str
    description: Optional[str]=None
    passive_bonus: Optional[str]=None
    cost_coins: int
    cost_gems: int
    rarity_tier: str
    preview_url: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadCompanionPets(BaseModel):
    pet_name: str
    description: Optional[str]=None
    passive_bonus: Optional[str]=None
    cost_coins: int
    cost_gems: int
    rarity_tier: str
    preview_url: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DailyMissions(BaseModel):
    title: str
    description: str
    mission_type: str
    target_value: int
    reward_coins: int
    reward_xp: int
    is_active: int
    valid_date: str


class ReadDailyMissions(BaseModel):
    title: str
    description: str
    mission_type: str
    target_value: int
    reward_coins: int
    reward_xp: int
    is_active: int
    valid_date: str
    class Config:
        from_attributes = True


class LeaderboardEntries(BaseModel):
    player_id: int
    run_session_id: int
    leaderboard_type: str
    rank_position: int
    high_score: int
    season_tag: Optional[str]=None
    recorded_at_dt: Optional[Any]=None


class ReadLeaderboardEntries(BaseModel):
    player_id: int
    run_session_id: int
    leaderboard_type: str
    rank_position: int
    high_score: int
    season_tag: Optional[str]=None
    recorded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerBadges(BaseModel):
    player_id: int
    badge_id: int
    earned_at_dt: Optional[Any]=None


class ReadPlayerBadges(BaseModel):
    player_id: int
    badge_id: int
    earned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerBans(BaseModel):
    player_id: int
    banned_by_admin_id: int
    reason: str
    is_active: int
    banned_at_dt: Optional[Any]=None
    expires_at_dt: Optional[Any]=None


class ReadPlayerBans(BaseModel):
    player_id: int
    banned_by_admin_id: int
    reason: str
    is_active: int
    banned_at_dt: Optional[Any]=None
    expires_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerBattlePass(BaseModel):
    player_id: int
    season_id: int
    is_premium: int
    current_tier: int
    purchased_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlayerBattlePass(BaseModel):
    player_id: int
    season_id: int
    is_premium: int
    current_tier: int
    purchased_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerCharacters(BaseModel):
    player_id: int
    character_id: int
    is_unlocked: int
    is_selected: int
    created_at_dt: Optional[Any]=None


class ReadPlayerCharacters(BaseModel):
    player_id: int
    character_id: int
    is_unlocked: int
    is_selected: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerFriends(BaseModel):
    player_id: int
    friend_player_id: int
    status: str
    created_at_dt: Optional[Any]=None


class ReadPlayerFriends(BaseModel):
    player_id: int
    friend_player_id: int
    status: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerMissionProgress(BaseModel):
    player_id: int
    mission_id: int
    current_value: int
    is_completed: int
    completed_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlayerMissionProgress(BaseModel):
    player_id: int
    mission_id: int
    current_value: int
    is_completed: int
    completed_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerPets(BaseModel):
    player_id: int
    pet_id: int
    is_equipped: int
    acquired_at_dt: Optional[Any]=None


class ReadPlayerPets(BaseModel):
    player_id: int
    pet_id: int
    is_equipped: int
    acquired_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerPowerUps(BaseModel):
    player_id: int
    power_up_id: int
    upgrade_level: int
    updated_at_dt: Optional[Any]=None


class ReadPlayerPowerUps(BaseModel):
    player_id: int
    power_up_id: int
    upgrade_level: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerSkins(BaseModel):
    player_id: int
    skin_id: int
    is_equipped: int
    acquired_at_dt: Optional[Any]=None


class ReadPlayerSkins(BaseModel):
    player_id: int
    skin_id: int
    is_equipped: int
    acquired_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerStorePurchases(BaseModel):
    player_id: int
    store_item_id: int
    purchase_price_coins: int
    purchase_price_gems: int
    purchased_at_dt: Optional[Any]=None


class ReadPlayerStorePurchases(BaseModel):
    player_id: int
    store_item_id: int
    purchase_price_coins: int
    purchase_price_gems: int
    purchased_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerTrailEffects(BaseModel):
    player_id: int
    trail_effect_id: int
    is_equipped: int
    acquired_at_dt: Optional[Any]=None


class ReadPlayerTrailEffects(BaseModel):
    player_id: int
    trail_effect_id: int
    is_equipped: int
    acquired_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Players(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    total_coins: int
    shadow_gems: int
    current_xp: int
    player_rank: int
    battle_pass_tier: int
    battle_pass_is_premium: int
    created_at_dt: Optional[Any]=None


class ReadPlayers(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    total_coins: int
    shadow_gems: int
    current_xp: int
    player_rank: int
    battle_pass_tier: int
    battle_pass_is_premium: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PowerUps(BaseModel):
    name: str
    description: Optional[str]=None
    effect_type: str
    base_duration_seconds: int
    upgrade_cost_coins: int
    max_upgrade_level: int


class ReadPowerUps(BaseModel):
    name: str
    description: Optional[str]=None
    effect_type: str
    base_duration_seconds: int
    upgrade_cost_coins: int
    max_upgrade_level: int
    class Config:
        from_attributes = True


class RunSessions(BaseModel):
    player_id: int
    character_id: int
    world_environment_id: int
    score: int
    distance_meters: float
    coins_collected: int
    xp_earned: int
    run_duration_seconds: int
    power_ups_used: int
    survival_meter_final: float
    is_ghost_replay_available: int
    created_at_dt: Optional[Any]=None


class ReadRunSessions(BaseModel):
    player_id: int
    character_id: int
    world_environment_id: int
    score: int
    distance_meters: float
    coins_collected: int
    xp_earned: int
    run_duration_seconds: int
    power_ups_used: int
    survival_meter_final: float
    is_ghost_replay_available: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StoreItems(BaseModel):
    item_name: str
    item_type: str
    description: Optional[str]=None
    cost_coins: int
    cost_gems: int
    is_limited_time: int
    available_from_dt: Optional[Any]=None
    available_until_dt: Optional[Any]=None
    preview_url: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadStoreItems(BaseModel):
    item_name: str
    item_type: str
    description: Optional[str]=None
    cost_coins: int
    cost_gems: int
    is_limited_time: int
    available_from_dt: Optional[Any]=None
    available_until_dt: Optional[Any]=None
    preview_url: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TrailEffects(BaseModel):
    effect_name: str
    description: Optional[str]=None
    cost_coins: int
    cost_gems: int
    rarity_tier: str
    preview_url: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadTrailEffects(BaseModel):
    effect_name: str
    description: Optional[str]=None
    cost_coins: int
    cost_gems: int
    rarity_tier: str
    preview_url: Optional[str]=None
    is_active: int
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


class WorldEnvironments(BaseModel):
    env_key: str
    display_name: str
    description: Optional[str]=None
    unlock_rank_required: int
    ambient_music_url: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_active: int


class ReadWorldEnvironments(BaseModel):
    env_key: str
    display_name: str
    description: Optional[str]=None
    unlock_rank_required: int
    ambient_music_url: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_active: int
    class Config:
        from_attributes = True




class PostDailyMissions(BaseModel):
    title: str = Field(..., max_length=200)
    description: str = Field(..., max_length=100)
    mission_type: str = Field(..., max_length=50)
    target_value: Union[int, float] = Field(...)
    reward_coins: Union[int, float] = Field(...)
    reward_xp: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    valid_date: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutDailyMissionsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=200)
    description: str = Field(..., max_length=100)
    mission_type: str = Field(..., max_length=50)
    target_value: Union[int, float] = Field(...)
    reward_coins: Union[int, float] = Field(...)
    reward_xp: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    valid_date: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostCompanionPets(BaseModel):
    pet_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    passive_bonus: Optional[str]=None
    cost_coins: Union[int, float] = Field(...)
    cost_gems: Union[int, float] = Field(...)
    rarity_tier: str = Field(..., max_length=20)
    preview_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerSkins(BaseModel):
    player_id: Union[int, float] = Field(...)
    skin_id: Union[int, float] = Field(...)
    is_equipped: Union[int, float] = Field(...)
    acquired_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerCharacters(BaseModel):
    player_id: Union[int, float] = Field(...)
    character_id: Union[int, float] = Field(...)
    is_unlocked: Union[int, float] = Field(...)
    is_selected: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerCharactersId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    character_id: Union[int, float] = Field(...)
    is_unlocked: Union[int, float] = Field(...)
    is_selected: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAdminAuditLogs(BaseModel):
    admin_user_id: Union[int, float] = Field(...)
    action_type: str = Field(..., max_length=100)
    target_entity: Optional[str]=None
    target_entity_id: Optional[Union[int, float]]=None
    action_detail: Optional[str]=None
    performed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAdminAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    admin_user_id: Union[int, float] = Field(...)
    action_type: str = Field(..., max_length=100)
    target_entity: Optional[str]=None
    target_entity_id: Optional[Union[int, float]]=None
    action_detail: Optional[str]=None
    performed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerPowerUps(BaseModel):
    player_id: Union[int, float] = Field(...)
    power_up_id: Union[int, float] = Field(...)
    upgrade_level: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerPowerUpsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    power_up_id: Union[int, float] = Field(...)
    upgrade_level: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBattlePassSeasons(BaseModel):
    season_name: str = Field(..., max_length=100)
    season_tag: str = Field(..., max_length=20)
    total_tiers: Union[int, float] = Field(...)
    premium_cost_gems: Union[int, float] = Field(...)
    start_date: str = Field(..., max_length=100)
    end_date: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBattlePassSeasonsId(BaseModel):
    id: str = Field(..., max_length=100)
    season_name: str = Field(..., max_length=100)
    season_tag: str = Field(..., max_length=20)
    total_tiers: Union[int, float] = Field(...)
    premium_cost_gems: Union[int, float] = Field(...)
    start_date: str = Field(..., max_length=100)
    end_date: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerTrailEffects(BaseModel):
    player_id: Union[int, float] = Field(...)
    trail_effect_id: Union[int, float] = Field(...)
    is_equipped: Union[int, float] = Field(...)
    acquired_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerTrailEffectsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    trail_effect_id: Union[int, float] = Field(...)
    is_equipped: Union[int, float] = Field(...)
    acquired_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerMissionProgress(BaseModel):
    player_id: Union[int, float] = Field(...)
    mission_id: Union[int, float] = Field(...)
    current_value: Union[int, float] = Field(...)
    is_completed: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCharacters(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    passive_ability: str = Field(..., max_length=100)
    active_ability: str = Field(..., max_length=100)
    unlock_cost_coins: Union[int, float] = Field(...)
    unlock_cost_gems: Union[int, float] = Field(...)
    is_premium: Union[int, float] = Field(...)
    rarity_tier: str = Field(..., max_length=20)

    class Config:
        from_attributes = True



class PutCharactersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    passive_ability: str = Field(..., max_length=100)
    active_ability: str = Field(..., max_length=100)
    unlock_cost_coins: Union[int, float] = Field(...)
    unlock_cost_gems: Union[int, float] = Field(...)
    is_premium: Union[int, float] = Field(...)
    rarity_tier: str = Field(..., max_length=20)

    class Config:
        from_attributes = True



class PostPlayerBattlePass(BaseModel):
    player_id: Union[int, float] = Field(...)
    season_id: Union[int, float] = Field(...)
    is_premium: Union[int, float] = Field(...)
    current_tier: Union[int, float] = Field(...)
    purchased_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerBattlePassId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    season_id: Union[int, float] = Field(...)
    is_premium: Union[int, float] = Field(...)
    current_tier: Union[int, float] = Field(...)
    purchased_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAchievementBadges(BaseModel):
    badge_name: str = Field(..., max_length=150)
    description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    criteria_type: str = Field(..., max_length=50)
    criteria_value: Union[int, float] = Field(...)
    reward_coins: Union[int, float] = Field(...)
    reward_xp: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutAchievementBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    badge_name: str = Field(..., max_length=150)
    description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    criteria_type: str = Field(..., max_length=50)
    criteria_value: Union[int, float] = Field(...)
    reward_coins: Union[int, float] = Field(...)
    reward_xp: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostPlayerStorePurchases(BaseModel):
    player_id: Union[int, float] = Field(...)
    store_item_id: Union[int, float] = Field(...)
    purchase_price_coins: Union[int, float] = Field(...)
    purchase_price_gems: Union[int, float] = Field(...)
    purchased_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerStorePurchasesId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    store_item_id: Union[int, float] = Field(...)
    purchase_price_coins: Union[int, float] = Field(...)
    purchase_price_gems: Union[int, float] = Field(...)
    purchased_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBattlePassRewards(BaseModel):
    season_id: Union[int, float] = Field(...)
    tier: Union[int, float] = Field(...)
    is_premium_track: Union[int, float] = Field(...)
    reward_type: str = Field(..., max_length=50)
    reward_value: Optional[Union[int, float]]=None
    cosmetic_item_id: Optional[Union[int, float]]=None
    description: Optional[str]=None

    class Config:
        from_attributes = True



class PutBattlePassRewardsId(BaseModel):
    id: str = Field(..., max_length=100)
    season_id: Union[int, float] = Field(...)
    tier: Union[int, float] = Field(...)
    is_premium_track: Union[int, float] = Field(...)
    reward_type: str = Field(..., max_length=50)
    reward_value: Optional[Union[int, float]]=None
    cosmetic_item_id: Optional[Union[int, float]]=None
    description: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaderboardEntries(BaseModel):
    player_id: Union[int, float] = Field(...)
    run_session_id: Union[int, float] = Field(...)
    leaderboard_type: str = Field(..., max_length=20)
    rank_position: Union[int, float] = Field(...)
    high_score: Union[int, float] = Field(...)
    season_tag: Optional[str]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaderboardEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    run_session_id: Union[int, float] = Field(...)
    leaderboard_type: str = Field(..., max_length=20)
    rank_position: Union[int, float] = Field(...)
    high_score: Union[int, float] = Field(...)
    season_tag: Optional[str]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerBadges(BaseModel):
    player_id: Union[int, float] = Field(...)
    badge_id: Union[int, float] = Field(...)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    badge_id: Union[int, float] = Field(...)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerMissionProgressId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    mission_id: Union[int, float] = Field(...)
    current_value: Union[int, float] = Field(...)
    is_completed: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerPets(BaseModel):
    player_id: Union[int, float] = Field(...)
    pet_id: Union[int, float] = Field(...)
    is_equipped: Union[int, float] = Field(...)
    acquired_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerPetsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    pet_id: Union[int, float] = Field(...)
    is_equipped: Union[int, float] = Field(...)
    acquired_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCharacterSkins(BaseModel):
    character_id: Union[int, float] = Field(...)
    skin_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    cost_coins: Union[int, float] = Field(...)
    cost_gems: Union[int, float] = Field(...)
    rarity_tier: str = Field(..., max_length=20)
    is_premium: Union[int, float] = Field(...)
    preview_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCharacterSkinsId(BaseModel):
    id: str = Field(..., max_length=100)
    character_id: Union[int, float] = Field(...)
    skin_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    cost_coins: Union[int, float] = Field(...)
    cost_gems: Union[int, float] = Field(...)
    rarity_tier: str = Field(..., max_length=20)
    is_premium: Union[int, float] = Field(...)
    preview_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerFriends(BaseModel):
    player_id: Union[int, float] = Field(...)
    friend_player_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerFriendsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    friend_player_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerBans(BaseModel):
    player_id: Union[int, float] = Field(...)
    banned_by_admin_id: Union[int, float] = Field(...)
    reason: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    banned_at_dt: Optional[str]=None
    expires_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerBansId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    banned_by_admin_id: Union[int, float] = Field(...)
    reason: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    banned_at_dt: Optional[str]=None
    expires_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCompanionPetsId(BaseModel):
    id: str = Field(..., max_length=100)
    pet_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    passive_bonus: Optional[str]=None
    cost_coins: Union[int, float] = Field(...)
    cost_gems: Union[int, float] = Field(...)
    rarity_tier: str = Field(..., max_length=20)
    preview_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayers(BaseModel):
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    total_coins: Union[int, float] = Field(...)
    shadow_gems: Union[int, float] = Field(...)
    current_xp: Union[int, float] = Field(...)
    player_rank: Union[int, float] = Field(...)
    battle_pass_tier: Union[int, float] = Field(...)
    battle_pass_is_premium: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerSkinsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    skin_id: Union[int, float] = Field(...)
    is_equipped: Union[int, float] = Field(...)
    acquired_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    total_coins: Union[int, float] = Field(...)
    shadow_gems: Union[int, float] = Field(...)
    current_xp: Union[int, float] = Field(...)
    player_rank: Union[int, float] = Field(...)
    battle_pass_tier: Union[int, float] = Field(...)
    battle_pass_is_premium: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTrailEffects(BaseModel):
    effect_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    cost_coins: Union[int, float] = Field(...)
    cost_gems: Union[int, float] = Field(...)
    rarity_tier: str = Field(..., max_length=20)
    preview_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTrailEffectsId(BaseModel):
    id: str = Field(..., max_length=100)
    effect_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    cost_coins: Union[int, float] = Field(...)
    cost_gems: Union[int, float] = Field(...)
    rarity_tier: str = Field(..., max_length=20)
    preview_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStoreItems(BaseModel):
    item_name: str = Field(..., max_length=150)
    item_type: str = Field(..., max_length=50)
    description: Optional[str]=None
    cost_coins: Union[int, float] = Field(...)
    cost_gems: Union[int, float] = Field(...)
    is_limited_time: Union[int, float] = Field(...)
    available_from_dt: Optional[str]=None
    available_until_dt: Optional[str]=None
    preview_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoreItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    item_name: str = Field(..., max_length=150)
    item_type: str = Field(..., max_length=50)
    description: Optional[str]=None
    cost_coins: Union[int, float] = Field(...)
    cost_gems: Union[int, float] = Field(...)
    is_limited_time: Union[int, float] = Field(...)
    available_from_dt: Optional[str]=None
    available_until_dt: Optional[str]=None
    preview_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPowerUps(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    effect_type: str = Field(..., max_length=50)
    base_duration_seconds: Union[int, float] = Field(...)
    upgrade_cost_coins: Union[int, float] = Field(...)
    max_upgrade_level: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostWorldEnvironments(BaseModel):
    env_key: str = Field(..., max_length=50)
    display_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    unlock_rank_required: Union[int, float] = Field(...)
    ambient_music_url: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutWorldEnvironmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    env_key: str = Field(..., max_length=50)
    display_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    unlock_rank_required: Union[int, float] = Field(...)
    ambient_music_url: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_active: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutPowerUpsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    effect_type: str = Field(..., max_length=50)
    base_duration_seconds: Union[int, float] = Field(...)
    upgrade_cost_coins: Union[int, float] = Field(...)
    max_upgrade_level: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostRunSessions(BaseModel):
    player_id: Union[int, float] = Field(...)
    character_id: Union[int, float] = Field(...)
    world_environment_id: Union[int, float] = Field(...)
    score: Union[int, float] = Field(...)
    distance_meters: Any = Field(...)
    coins_collected: Union[int, float] = Field(...)
    xp_earned: Union[int, float] = Field(...)
    run_duration_seconds: Union[int, float] = Field(...)
    power_ups_used: Union[int, float] = Field(...)
    survival_meter_final: Any = Field(...)
    is_ghost_replay_available: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRunSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    character_id: Union[int, float] = Field(...)
    world_environment_id: Union[int, float] = Field(...)
    score: Union[int, float] = Field(...)
    distance_meters: Any = Field(...)
    coins_collected: Union[int, float] = Field(...)
    xp_earned: Union[int, float] = Field(...)
    run_duration_seconds: Union[int, float] = Field(...)
    power_ups_used: Union[int, float] = Field(...)
    survival_meter_final: Any = Field(...)
    is_ghost_replay_available: Union[int, float] = Field(...)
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



# Query Parameter Validation Schemas

class GetAchievementBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_achievement_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyMissionsIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_missions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCompanionPetsIdQueryParams(BaseModel):
    """Query parameter validation for get_companion_pets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerSkinsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_skins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerCharactersIdQueryParams(BaseModel):
    """Query parameter validation for get_player_characters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerCharactersIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_characters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAdminAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_admin_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdminAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_admin_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerPowerUpsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_power_ups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerPowerUpsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_power_ups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBattlePassSeasonsIdQueryParams(BaseModel):
    """Query parameter validation for get_battle_pass_seasons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerTrailEffectsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_trail_effects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerTrailEffectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_trail_effects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBattlePassSeasonsIdQueryParams(BaseModel):
    """Query parameter validation for delete_battle_pass_seasons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerMissionProgressIdQueryParams(BaseModel):
    """Query parameter validation for get_player_mission_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCharactersIdQueryParams(BaseModel):
    """Query parameter validation for get_characters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCharactersIdQueryParams(BaseModel):
    """Query parameter validation for delete_characters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerBattlePassIdQueryParams(BaseModel):
    """Query parameter validation for get_player_battle_pass_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerBattlePassIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_battle_pass_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyMissionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_missions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAchievementBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_achievement_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPowerUpsIdQueryParams(BaseModel):
    """Query parameter validation for get_power_ups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerStorePurchasesIdQueryParams(BaseModel):
    """Query parameter validation for get_player_store_purchases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerStorePurchasesIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_store_purchases_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBattlePassRewardsIdQueryParams(BaseModel):
    """Query parameter validation for get_battle_pass_rewards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_player_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBattlePassRewardsIdQueryParams(BaseModel):
    """Query parameter validation for delete_battle_pass_rewards_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerMissionProgressIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_mission_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerPetsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_pets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerPetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_pets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCharacterSkinsIdQueryParams(BaseModel):
    """Query parameter validation for get_character_skins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCharacterSkinsIdQueryParams(BaseModel):
    """Query parameter validation for delete_character_skins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerFriendsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_friends_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerBansIdQueryParams(BaseModel):
    """Query parameter validation for get_player_bans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerBansIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_bans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCompanionPetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_companion_pets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayersIdQueryParams(BaseModel):
    """Query parameter validation for get_players_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerFriendsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_friends_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerSkinsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_skins_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayersIdQueryParams(BaseModel):
    """Query parameter validation for delete_players_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTrailEffectsIdQueryParams(BaseModel):
    """Query parameter validation for get_trail_effects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTrailEffectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_trail_effects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoreItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_store_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoreItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_store_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWorldEnvironmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_world_environments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWorldEnvironmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_world_environments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePowerUpsIdQueryParams(BaseModel):
    """Query parameter validation for delete_power_ups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRunSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_run_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRunSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_run_sessions_id"""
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
