import os
from datetime import datetime

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands, tasks
from dotenv import load_dotenv

from config import (
    HISTORY_FILE,
    ALL_SKILLS,
    COMBAT_SKILLS,
    SKILLING_SKILLS,
    get_guild_config,
    save_guild_config,
    load_json,
    save_json,
    xp_to_level,
)

SKILL_FILTER_CHOICES = [
    app_commands.Choice(name="All", value="all"),
    app_commands.Choice(name="All Combat", value="all_combat"),
    app_commands.Choice(name="All Skills", value="all_skills"),
    app_commands.Choice(name="Agility", value="Agility"),
    app_commands.Choice(name="Archery", value="Archery"),
    app_commands.Choice(name="Brewing", value="Brewing"),
    app_commands.Choice(name="Carpentry", value="Carpentry"),
    app_commands.Choice(name="Cooking", value="Cooking"),
    app_commands.Choice(name="Crafting", value="Crafting"),
    app_commands.Choice(name="Defence", value="Defence"),
    app_commands.Choice(name="Enchanting", value="Enchanting"),
    app_commands.Choice(name="Exterminating", value="Exterminating"),
    app_commands.Choice(name="Farming", value="Farming"),
    app_commands.Choice(name="Fishing", value="Fishing"),
    app_commands.Choice(name="Foraging", value="Foraging"),
    app_commands.Choice(name="Health", value="Health"),
    app_commands.Choice(name="Invocation", value="Invocation"),
    app_commands.Choice(name="Magic", value="Magic"),
    app_commands.Choice(name="Mining", value="Mining"),
    app_commands.Choice(name="Plundering", value="Plundering"),
    app_commands.Choice(name="Rigour", value="Rigour"),
    app_commands.Choice(name="Smithing", value="Smithing"),
    app_commands.Choice(name="Strength", value="Strength"),
    app_commands.Choice(name="Woodcutting", value="Woodcutting"),
]

load_dotenv()
TOKEN = os.getenv("DISCORD_BOT_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)


# --- API ---

async def fetch_clan_data(clan_name: str, hours: int) -> dict | None:
    url = f"https://query.idleclans.com/api/Clan/{clan_name}/experience?hours={hours}"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                return await resp.json()
            return None


# --- Embed Builders ---

# --- Embed Builder ---

def build_leaderboard_embed(data: dict, clan_name: str, skill_filter: str = "all") -> discord.Embed:
    """Build leaderboard as a grouped list."""
    # Collect all skills and player levels
    skill_players = {}
    for player in data["playerContributions"]:
        username = player["username"]
        for skill, info in player["skills"].items():
            skill_players.setdefault(skill, []).append((username, info["level"]))

    for skill in skill_players:
        skill_players[skill].sort(key=lambda x: x[1], reverse=True)

    # Determine which skills to show
    if skill_filter == "all":
        skills_to_show = ALL_SKILLS
    elif skill_filter == "all_combat":
        skills_to_show = COMBAT_SKILLS
    elif skill_filter == "all_skills":
        skills_to_show = SKILLING_SKILLS
    elif skill_filter.startswith("_sep"):
        skills_to_show = ALL_SKILLS  # fallback
    else:
        skills_to_show = [skill_filter]

    # Build grouped output
    medals = ["🥇", "🥈", "🥉"]
    sections = []

    # Decide if we need group headers
    show_groups = skill_filter in ("all", "all_combat", "all_skills") and len(skills_to_show) > 1

    if show_groups and skill_filter == "all":
        # Show both groups
        for group_name, group_skills in [("⚔️ Combat", COMBAT_SKILLS), ("🛠️ Skills", SKILLING_SKILLS)]:
            group_lines = [f"\n**{group_name}**"]
            for skill in sorted(group_skills):
                if skill not in skill_players:
                    continue
                group_lines.append(f"**{skill}**")
                for i, (name, level) in enumerate(skill_players[skill][:3]):
                    group_lines.append(f"{medals[i]} {name} ({level})")
            sections.append("\n".join(group_lines))
    else:
        # Single group or single skill
        for skill in sorted(skills_to_show):
            if skill not in skill_players:
                continue
            lines = [f"**{skill}**"]
            for i, (name, level) in enumerate(skill_players[skill][:3]):
                lines.append(f"{medals[i]} {name} ({level})")
            sections.append("\n".join(lines))

    description = "\n\n".join(sections)

    # Title suffix
    if skill_filter == "all":
        subtitle = "All Skills"
    elif skill_filter == "all_combat":
        subtitle = "Combat"
    elif skill_filter == "all_skills":
        subtitle = "Skilling"
    else:
        subtitle = skill_filter

    embed = discord.Embed(
        title=f"🏆 {clan_name} — Skill Leaderboard",
        description=f"Top 3 players by level — {subtitle}\n{description}",
        color=0x1A1AFF,
        timestamp=datetime.utcnow()
    )
    return embed

def build_xpgains_embed(data: dict, clan_name: str, hours: int, guild_id: str) -> discord.Embed:
    """Build the XP gains embed."""
    skill_totals = data["skillTotals"]
    total_xp = data["totalExperience"]

    sorted_skills = sorted(skill_totals.items(), key=lambda x: x[1], reverse=True)

    top3_lines = []
    other_lines = []
    medal_icons = ["🥇", "🥈", "🥉"]

    for i, (skill, xp) in enumerate(sorted_skills):
        entry = f"**{skill}**: +{xp:,.0f} XP"
        if i < 3:
            top3_lines.append(f"{medal_icons[i]} {entry}")
        else:
            other_lines.append(entry)

    # Build period string
    if hours > 24:
        days = hours / 24
        if days == int(days):
            period = f"**{hours}** hours ({int(days)} days)"
        else:
            period = f"**{hours}** hours ({days:.2f} days)"
    else:
        period = f"**{hours}** hours"

    description = (
        f"In the last {period}, **{clan_name}** gained **+{total_xp:,.0f}** total XP.\n\n"
        f"**🏆 Top 3 Skills by XP Gained:**\n"
        + "\n".join(top3_lines)
        + "\n\n**Other Skills:**\n"
        + "\n".join(other_lines)
    )

    embed = discord.Embed(
        title=f"📊 {clan_name} — XP Gains",
        description=description,
        color=0x08ED78,
        timestamp=datetime.utcnow()
    )
    return embed

# --- Slash Commands ---

@bot.tree.command(name="setclan", description="Set the clan name for this server")
@app_commands.describe(clan_name="The clan name to track")
async def setclan(interaction: discord.Interaction, clan_name: str):
    guild_id = str(interaction.guild_id)
    config = get_guild_config(guild_id)
    config["clan_name"] = clan_name
    save_guild_config(guild_id, config)
    await interaction.response.send_message(f"✅ Clan set to **{clan_name}**")


@bot.tree.command(name="sethours", description="Set the default hours range for XP tracking")
@app_commands.describe(hours="Number of hours to look back")
async def sethours(interaction: discord.Interaction, hours: int):
    guild_id = str(interaction.guild_id)
    config = get_guild_config(guild_id)
    config["hours"] = hours
    save_guild_config(guild_id, config)
    await interaction.response.send_message(f"✅ Default hours set to **{hours}**")


@bot.tree.command(name="setschedule", description="Set weekly leaderboard schedule")
@app_commands.describe(day="Day of week (0=Mon, 6=Sun)", hour="Hour 0-23", minute="Minute 0-59")
async def setschedule(interaction: discord.Interaction, day: int, hour: int, minute: int = 0):
    guild_id = str(interaction.guild_id)
    config = get_guild_config(guild_id)
    config["weekly_day"] = day
    config["weekly_hour"] = hour
    config["weekly_minute"] = minute
    save_guild_config(guild_id, config)
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    await interaction.response.send_message(
        f"✅ Weekly leaderboard: **{days[day]} at {hour:02d}:{minute:02d}**"
    )


@bot.tree.command(name="setchannel", description="Set the channel for scheduled messages")
@app_commands.describe(channel="Channel for bot updates")
async def setchannel(interaction: discord.Interaction, channel: discord.TextChannel):
    guild_id = str(interaction.guild_id)
    config = get_guild_config(guild_id)
    config["channel_id"] = channel.id
    save_guild_config(guild_id, config)
    await interaction.response.send_message(f"✅ Updates channel: {channel.mention}")


@bot.tree.command(name="leaderboard", description="Show top 3 players per skill by level")
@app_commands.describe(skill="Filter by skill or category (default: All)")
@app_commands.choices(skill=SKILL_FILTER_CHOICES)
async def leaderboard(interaction: discord.Interaction, skill: app_commands.Choice[str] = None):
    await interaction.response.defer()
    guild_id = str(interaction.guild_id)
    config = get_guild_config(guild_id)
    clan_name = config["clan_name"]

    # Levels are a snapshot, hours doesn't matter but API requires it
    data = await fetch_clan_data(clan_name, 24)
    if not data:
        await interaction.followup.send("❌ Failed to fetch clan data. Check clan name.")
        return

    skill_filter = skill.value if skill else "all"
    embed = build_leaderboard_embed(data, clan_name, skill_filter)
    await interaction.followup.send(embed=embed)


@bot.tree.command(name="xpgains", description="Show clan total XP gains per skill")
@app_commands.describe(hours="Hours to look back (optional)")
async def xpgains(interaction: discord.Interaction, hours: int = None):
    await interaction.response.defer()
    guild_id = str(interaction.guild_id)
    config = get_guild_config(guild_id)
    h = hours or config.get("hours", 24)
    data = await fetch_clan_data(config["clan_name"], h)
    if not data:
        await interaction.followup.send("❌ Failed to fetch clan data. Check clan name.")
        return
    await interaction.followup.send(embed=build_xpgains_embed(data, config["clan_name"], h, guild_id))


# --- Scheduled Tasks ---

@tasks.loop(minutes=1)
async def scheduled_weekly():
    now = datetime.now()
    from config import load_json, CONFIG_FILE
    config = load_json(CONFIG_FILE)
    for guild_id, gc in config.items():
        if not gc.get("channel_id"):
            continue
        if (now.weekday() == gc.get("weekly_day", 6)
                and now.hour == gc.get("weekly_hour", 20)
                and now.minute == gc.get("weekly_minute", 0)):
            channel = bot.get_channel(gc["channel_id"])
            if not channel:
                continue
            data = await fetch_clan_data(gc["clan_name"], 168)
            if data:
                await channel.send(embed=build_leaderboard_embed(data, gc["clan_name"], 168))


@tasks.loop(minutes=1)
async def scheduled_daily():
    now = datetime.now()
    from config import load_json, CONFIG_FILE
    config = load_json(CONFIG_FILE)
    for guild_id, gc in config.items():
        if not gc.get("channel_id"):
            continue
        if now.hour == 0 and now.minute == 0:
            channel = bot.get_channel(gc["channel_id"])
            if not channel:
                continue
            hours = gc.get("hours", 24)
            data = await fetch_clan_data(gc["clan_name"], hours)
            if data:
                await channel.send(embed=build_xpgains_embed(data, gc["clan_name"], hours, guild_id))


@scheduled_weekly.before_loop
async def before_weekly():
    await bot.wait_until_ready()


@scheduled_daily.before_loop
async def before_daily():
    await bot.wait_until_ready()


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    await bot.tree.sync()
    scheduled_weekly.start()
    scheduled_daily.start()


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    synced = await bot.tree.sync() 
    await bot.tree.sync()
    print(f"Synced {len(synced)} command(s) globally")
    scheduled_weekly.start()
    scheduled_daily.start()

if __name__ == "__main__":
    bot.run(TOKEN)