import discord
from discord.ext import commands
from discord import app_commands
import random
import asyncio
import os
TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

active = {
    "players": [],
    "per_team": 0,
    "seconds": 0
}


class JoinView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Join", style=discord.ButtonStyle.green)
    async def join(self, interaction: discord.Interaction, button: discord.ui.Button):
        user = interaction.user

        if user in active["players"]:
            await interaction.response.send_message("Already joined!", ephemeral=True)
            return

        active["players"].append(user)
        await interaction.response.send_message("Joined!", ephemeral=True)


def convert_to_seconds(value: int, unit: str):
    unit = unit.lower()

    if unit == "minutes":
        return value * 60
    elif unit == "hours":
        return value * 3600
    elif unit == "days":
        return value * 86400
    else:
        return value * 60  # fallback


async def finish(channel: discord.TextChannel):
    await asyncio.sleep(active["seconds"])

    players = active["players"]
    per_team = active["per_team"]

    if not players:
        await channel.send("No players joined.")
        return

    random.shuffle(players)

    teams = [[] for _ in range(per_team)]

    for i, user in enumerate(players):
        teams[i % per_team].append(user)

    msg = "**FINAL TEAMS**\n\n"

    for i, team in enumerate(teams, 1):
        msg += f"**Team {i}:**\n"
        for u in team:
            msg += f"- {u.mention}\n"
        msg += "\n"

    await channel.send(msg)


@bot.tree.command(name="tcreate", description="Create a team event")
@app_commands.describe(
    per_team="Players per team",
    duration="Time amount",
    unit="minutes, hours, or days",
    text="Event description"
)
async def tcreate(interaction: discord.Interaction,
                   per_team: int,
                   duration: int,
                   unit: str,
                   text: str):

    active["players"] = []
    active["per_team"] = per_team
    active["seconds"] = convert_to_seconds(duration, unit)

    embed = discord.Embed(
        title="🎮 Team Event",
        description=text,
        color=discord.Color.blue()
    )

    embed.add_field(name="Players per team", value=str(per_team))
    embed.add_field(name="Duration", value=f"{duration} {unit}")

    view = JoinView()

    await interaction.response.send_message(embed=embed, view=view)

    bot.loop.create_task(finish(interaction.channel))


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user}")


bot.run(TOKEN)