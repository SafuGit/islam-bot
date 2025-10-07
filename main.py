import discord
from discord.ext import commands
from discord import app_commands
import os

from dotenv import load_dotenv
from moderation import ModerationSystem

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

load_dotenv()

bot = commands.Bot(command_prefix=".", intents=intents, help_command=None)
moderation_system = ModerationSystem()

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} guilds')
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash commands")
    except Exception as e:
        print(f"Failed to sync commands: {e}")

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    
    if await moderation_system.check_message(message, bot):
        return
    
    await bot.process_commands(message)

@bot.command(name='ban')
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason="No reason provided"):
    try:
        await member.ban(reason=f"Banned by {ctx.author}: {reason}")
        embed = discord.Embed(
            title="🔨 Member Banned",
            description=f"{member.mention} has been banned",
            color=discord.Color.red()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"Failed to ban member: {str(e)}")

@bot.tree.command(name="ban", description="Ban a member from the server")
@app_commands.describe(member="The member to ban", reason="Reason for banning")
@app_commands.checks.has_permissions(ban_members=True)
async def slash_ban(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
    try:
        await member.ban(reason=f"Banned by {interaction.user}: {reason}")
        embed = discord.Embed(
            title="🔨 Member Banned",
            description=f"{member.mention} has been banned",
            color=discord.Color.red()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to ban member: {str(e)}", ephemeral=True)

@bot.command(name='kick')
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, reason="No reason provided"):
    try:
        await member.kick(reason=f"Kicked by {ctx.author}: {reason}")
        embed = discord.Embed(
            title="👢 Member Kicked",
            description=f"{member.mention} has been kicked",
            color=discord.Color.orange()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"Failed to kick member: {str(e)}")

@bot.command(name='mute')
@commands.has_permissions(moderate_members=True)
async def mute(ctx, member: discord.Member, duration: int = 60, *, reason="No reason provided"):
    try:
        import datetime
        await member.timeout(datetime.timedelta(minutes=duration), reason=f"Muted by {ctx.author}: {reason}")
        embed = discord.Embed(
            title="🔇 Member Muted",
            description=f"{member.mention} has been muted for {duration} minutes",
            color=discord.Color.yellow()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"Failed to mute member: {str(e)}")

@bot.command(name='unmute')
@commands.has_permissions(moderate_members=True)
async def unmute(ctx, member: discord.Member):
    try:
        await member.timeout(None)
        embed = discord.Embed(
            title="🔊 Member Unmuted",
            description=f"{member.mention} has been unmuted",
            color=discord.Color.green()
        )
        embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"Failed to unmute member: {str(e)}")

@bot.command(name='warn')
@commands.has_permissions(moderate_members=True)
async def warn(ctx, member: discord.Member, *, reason="No reason provided"):
    try:
        embed = discord.Embed(
            title="⚠️ Warning Issued",
            description=f"{member.mention} has been warned",
            color=discord.Color.gold()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
        await ctx.send(embed=embed)
        
        try:
            dm_embed = discord.Embed(
                title="⚠️ You've been warned",
                description=f"You've received a warning in {ctx.guild.name}",
                color=discord.Color.gold()
            )
            dm_embed.add_field(name="Reason", value=reason, inline=False)
            await member.send(embed=dm_embed)
        except:
            await ctx.send(f"Could not DM {member.mention} about the warning.")
    except Exception as e:
        await ctx.send(f"Failed to warn member: {str(e)}")

@bot.command(name='purge')
@commands.has_permissions(manage_messages=True)
async def purge(ctx, amount: int):
    try:
        if amount < 1 or amount > 100:
            await ctx.send("Please specify a number between 1 and 100")
            return
        
        deleted = await ctx.channel.purge(limit=amount + 1)
        
        embed = discord.Embed(
            title="🧹 Messages Purged",
            description=f"Deleted {len(deleted) - 1} messages",
            color=discord.Color.blue()
        )
        embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
        msg = await ctx.send(embed=embed)
        
        import asyncio
        await asyncio.sleep(3)
        await msg.delete()
    except Exception as e:
        await ctx.send(f"Failed to purge messages: {str(e)}")

@bot.command(name='lock')
@commands.has_permissions(manage_channels=True)
async def lock(ctx):
    try:
        await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=False)
        embed = discord.Embed(
            title="🔒 Channel Locked",
            description=f"{ctx.channel.mention} has been locked",
            color=discord.Color.red()
        )
        embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"Failed to lock channel: {str(e)}")

@bot.command(name='unlock')
@commands.has_permissions(manage_channels=True)
async def unlock(ctx):
    try:
        await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=True)
        embed = discord.Embed(
            title="🔓 Channel Unlocked",
            description=f"{ctx.channel.mention} has been unlocked",
            color=discord.Color.green()
        )
        embed.add_field(name="Moderator", value=ctx.author.mention, inline=False)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"Failed to unlock channel: {str(e)}")

@bot.command(name='slowmode')
@commands.has_permissions(manage_channels=True)
async def slowmode(ctx, seconds: int = 0):
    try:
        await ctx.channel.edit(slowmode_delay=seconds)
        if seconds == 0:
            await ctx.send(f"Slowmode has been disabled in {ctx.channel.mention}")
        else:
            await ctx.send(f"Slowmode set to {seconds} seconds in {ctx.channel.mention}")
    except Exception as e:
        await ctx.send(f"Failed to set slowmode: {str(e)}")

@bot.command(name='analyze')
@commands.has_permissions(moderate_members=True)
async def analyze(ctx, *, text: str = None):
    if not text:
        await ctx.send("❌ Please provide text to analyze")
        return
    async with ctx.typing():
        result = await moderation_system.analyze_message_sentiment(text)
    if "error" in result:
        await ctx.send(f"❌ Error: {result['error']}")
        return
    embed = discord.Embed(title="🔍 Content Analysis", color=discord.Color.blue())
    embed.add_field(name="Sentiment", value=result.get('sentiment', 'N/A').upper(), inline=True)
    embed.add_field(name="Score", value=f"{result.get('score', 0)*100:.1f}%", inline=True)
    embed.add_field(name="Toxicity", value=f"{result.get('toxicity', 0)*100:.1f}%", inline=True)
    embed.add_field(name="Analysis", value=result.get('analysis', 'No analysis'), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='checkprofile')
@commands.has_permissions(moderate_members=True)
async def checkprofile(ctx, member: discord.Member):
    async with ctx.typing():
        result = await moderation_system.check_user_profile(member)
    if "error" in result:
        await ctx.send(f"❌ Error: {result['error']}")
        return
    color = discord.Color.red() if result.get('suspicious') else discord.Color.green()
    embed = discord.Embed(title=f"👤 Profile Check: {member.name}", color=color)
    embed.add_field(name="Suspicious", value="⚠️ Yes" if result.get('suspicious') else "✅ No", inline=True)
    embed.add_field(name="Risk Level", value=result.get('risk_level', 'N/A').upper(), inline=True)
    embed.add_field(name="Trust Score", value=f"{result.get('trust_score', 0):.1f}/100", inline=True)
    if result.get('reasons'):
        embed.add_field(name="Reasons", value="\n".join(result['reasons']), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='scanhistory')
@commands.has_permissions(moderate_members=True)
async def scanhistory(ctx, member: discord.Member, limit: int = 50):
    async with ctx.typing():
        messages = []
        async for msg in ctx.channel.history(limit=200):
            if msg.author == member and len(messages) < limit:
                messages.append(msg.content[:100])
        if not messages:
            await ctx.send(f"❌ No messages found from {member.mention}")
            return
        result = await moderation_system.analyze_user_history(messages)
    if "error" in result:
        await ctx.send(f"❌ Error: {result['error']}")
        return
    embed = discord.Embed(title=f"📊 History Scan: {member.name}", color=discord.Color.blue())
    embed.add_field(name="Behavior Score", value=f"{result.get('behavior_score', 0):.1f}/100", inline=True)
    embed.add_field(name="Messages Analyzed", value=str(len(messages)), inline=True)
    if result.get('red_flags'):
        embed.add_field(name="⚠️ Red Flags", value="\n".join(result['red_flags'][:5]), inline=False)
    if result.get('positive_traits'):
        embed.add_field(name="✅ Positive Traits", value="\n".join(result['positive_traits'][:5]), inline=False)
    embed.add_field(name="Recommendation", value=result.get('recommendation', 'N/A'), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='sentiment')
@commands.has_permissions(moderate_members=True)
async def sentiment(ctx, *, text: str = None):
    if not text:
        await ctx.send("❌ Please provide text to analyze")
        return
    async with ctx.typing():
        result = await moderation_system.analyze_message_sentiment(text)
    if "error" in result:
        await ctx.send(f"❌ Error: {result['error']}")
        return
    sentiment = result.get('sentiment', 'neutral')
    color = discord.Color.green() if sentiment == 'positive' else discord.Color.red() if sentiment == 'negative' else discord.Color.light_gray()
    embed = discord.Embed(title="💭 Sentiment Analysis", color=color)
    embed.add_field(name="Sentiment", value=sentiment.upper(), inline=True)
    embed.add_field(name="Confidence", value=f"{result.get('score', 0)*100:.1f}%", inline=True)
    await ctx.send(embed=embed)

@bot.command(name='checkspam')
@commands.has_permissions(moderate_members=True)
async def checkspam(ctx, *, text: str = None):
    if not text:
        await ctx.send("❌ Please provide text to check")
        return
    async with ctx.typing():
        result = await moderation_system.check_spam(text)
    if "error" in result:
        await ctx.send(f"❌ Error: {result['error']}")
        return
    is_spam = result.get('is_spam', False)
    color = discord.Color.red() if is_spam else discord.Color.green()
    embed = discord.Embed(title="🚫 Spam Check", color=color)
    embed.add_field(name="Is Spam", value="⚠️ Yes" if is_spam else "✅ No", inline=True)
    embed.add_field(name="Confidence", value=f"{result.get('confidence', 0)*100:.1f}%", inline=True)
    if is_spam:
        embed.add_field(name="Type", value=result.get('spam_type', 'N/A'), inline=True)
        embed.add_field(name="Reason", value=result.get('reason', 'N/A'), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='checklink')
@commands.has_permissions(moderate_members=True)
async def checklink(ctx, url: str):
    async with ctx.typing():
        result = await moderation_system.check_link_safety(url)
    if "error" in result:
        await ctx.send(f"❌ Error: {result['error']}")
        return
    safe = result.get('safe', False)
    color = discord.Color.green() if safe else discord.Color.red()
    embed = discord.Embed(title="🔗 Link Safety Check", color=color)
    embed.add_field(name="Safe", value="✅ Yes" if safe else "⚠️ No", inline=True)
    embed.add_field(name="Risk Level", value=result.get('risk_level', 'N/A').upper(), inline=True)
    if result.get('concerns'):
        embed.add_field(name="Concerns", value="\n".join(result['concerns'][:5]), inline=False)
    embed.add_field(name="Recommendation", value=result.get('recommendation', 'N/A'), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='antiraid')
@commands.has_permissions(administrator=True)
async def antiraid(ctx):
    recent_joins = len([m for m in ctx.guild.members if (discord.utils.utcnow() - m.joined_at).total_seconds() < 300]) if ctx.guild.members else 0
    async with ctx.typing():
        result = await moderation_system.detect_raid_pattern(recent_joins)
    if "error" in result:
        await ctx.send(f"❌ Error: {result['error']}")
        return
    is_raid = result.get('is_raid', False)
    color = discord.Color.red() if is_raid else discord.Color.green()
    embed = discord.Embed(title="🛡️ Raid Detection", color=color)
    embed.add_field(name="Recent Joins", value=str(recent_joins), inline=True)
    embed.add_field(name="Raid Detected", value="⚠️ Yes" if is_raid else "✅ No", inline=True)
    embed.add_field(name="Confidence", value=f"{result.get('confidence', 0)*100:.1f}%", inline=True)
    if is_raid:
        embed.add_field(name="Severity", value=result.get('severity', 'N/A').upper(), inline=True)
        embed.add_field(name="Action Needed", value=result.get('action_needed', 'N/A'), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='serverhealth')
@commands.has_permissions(administrator=True)
async def serverhealth(ctx):
    server_data = f"Members: {ctx.guild.member_count}, Channels: {len(ctx.guild.channels)}, Roles: {len(ctx.guild.roles)}, Created: {ctx.guild.created_at}"
    async with ctx.typing():
        result = await moderation_system.analyze_server_health(server_data)
    if "error" in result:
        await ctx.send(f"❌ Error: {result['error']}")
        return
    health = float(result.get('health_score', 0))
    color = discord.Color.green() if health > 70 else discord.Color.orange() if health > 40 else discord.Color.red()
    embed = discord.Embed(title="🏥 Server Health Report", color=color)
    embed.add_field(name="Health Score", value=f"{health:.1f}/100", inline=True)
    embed.add_field(name="Server Name", value=ctx.guild.name, inline=True)
    if result.get('issues'):
        embed.add_field(name="⚠️ Issues", value="\n".join(result['issues'][:5]), inline=False)
    if result.get('recommendations'):
        embed.add_field(name="💡 Recommendations", value="\n".join(result['recommendations'][:5]), inline=False)
    if result.get('positive_aspects'):
        embed.add_field(name="✅ Positive Aspects", value="\n".join(result['positive_aspects'][:3]), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='suggest')
@commands.has_permissions(moderate_members=True)
async def suggest(ctx, *, context: str):
    async with ctx.typing():
        result = await moderation_system.suggest_moderation_action(context)
    if "error" in result:
        await ctx.send(f"❌ Error: {result['error']}")
        return
    embed = discord.Embed(title="🤖 AI Moderation Suggestion", color=discord.Color.purple())
    embed.add_field(name="Suggested Action", value=result.get('action', 'N/A'), inline=False)
    embed.add_field(name="Severity", value=result.get('severity', 'N/A').upper(), inline=True)
    embed.add_field(name="Reasoning", value=result.get('reasoning', 'N/A'), inline=False)
    if result.get('alternatives'):
        embed.add_field(name="Alternatives", value="\n".join(result['alternatives'][:3]), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='detectlang')
@commands.has_permissions(moderate_members=True)
async def detectlang(ctx, *, text: str):
    async with ctx.typing():
        result = await moderation_system.detect_language(text)
    if "error" in result:
        await ctx.send(f"❌ Error: {result['error']}")
        return
    embed = discord.Embed(title="🌍 Language Detection", color=discord.Color.blue())
    embed.add_field(name="Language", value=result.get('language', 'N/A'), inline=True)
    embed.add_field(name="Confidence", value=f"{result.get('confidence', 0)*100:.1f}%", inline=True)
    embed.add_field(name="Contains Profanity", value="⚠️ Yes" if result.get('contains_profanity') else "✅ No", inline=True)
    await ctx.send(embed=embed)

@bot.command(name='massban')
@commands.has_permissions(ban_members=True)
async def massban(ctx, *members: discord.Member, reason="Mass ban"):
    if not members:
        await ctx.send("❌ Please mention members to ban")
        return
    banned = []
    failed = []
    for member in members[:10]:
        try:
            await member.ban(reason=f"Mass ban by {ctx.author}: {reason}")
            banned.append(member.name)
        except:
            failed.append(member.name)
    embed = discord.Embed(title="🔨 Mass Ban Complete", color=discord.Color.red())
    embed.add_field(name="Banned", value=f"{len(banned)} members", inline=True)
    embed.add_field(name="Failed", value=f"{len(failed)} members", inline=True)
    if banned:
        embed.add_field(name="Banned Users", value=", ".join(banned[:10]), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='masskick')
@commands.has_permissions(kick_members=True)
async def masskick(ctx, *members: discord.Member, reason="Mass kick"):
    if not members:
        await ctx.send("❌ Please mention members to kick")
        return
    kicked = []
    failed = []
    for member in members[:10]:
        try:
            await member.kick(reason=f"Mass kick by {ctx.author}: {reason}")
            kicked.append(member.name)
        except:
            failed.append(member.name)
    embed = discord.Embed(title="👢 Mass Kick Complete", color=discord.Color.orange())
    embed.add_field(name="Kicked", value=f"{len(kicked)} members", inline=True)
    embed.add_field(name="Failed", value=f"{len(failed)} members", inline=True)
    if kicked:
        embed.add_field(name="Kicked Users", value=", ".join(kicked[:10]), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='nickname')
@commands.has_permissions(manage_nicknames=True)
async def nickname(ctx, member: discord.Member, *, nick: str = None):
    try:
        await member.edit(nick=nick)
        embed = discord.Embed(title="✏️ Nickname Changed", color=discord.Color.blue())
        embed.add_field(name="User", value=member.mention, inline=True)
        embed.add_field(name="New Nickname", value=nick or "Reset", inline=True)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Failed to change nickname: {str(e)}")

@bot.command(name='lockall')
@commands.has_permissions(administrator=True)
async def lockall(ctx):
    locked = 0
    for channel in ctx.guild.text_channels:
        try:
            await channel.set_permissions(ctx.guild.default_role, send_messages=False)
            locked += 1
        except:
            pass
    embed = discord.Embed(title="🔒 Server Lockdown", color=discord.Color.red())
    embed.add_field(name="Channels Locked", value=str(locked), inline=True)
    embed.add_field(name="Moderator", value=ctx.author.mention, inline=True)
    await ctx.send(embed=embed)

@bot.command(name='unlockall')
@commands.has_permissions(administrator=True)
async def unlockall(ctx):
    unlocked = 0
    for channel in ctx.guild.text_channels:
        try:
            await channel.set_permissions(ctx.guild.default_role, send_messages=True)
            unlocked += 1
        except:
            pass
    embed = discord.Embed(title="🔓 Server Unlocked", color=discord.Color.green())
    embed.add_field(name="Channels Unlocked", value=str(unlocked), inline=True)
    embed.add_field(name="Moderator", value=ctx.author.mention, inline=True)
    await ctx.send(embed=embed)

@bot.command(name='nuke')
@commands.has_permissions(manage_channels=True)
async def nuke(ctx):
    channel_position = ctx.channel.position
    new_channel = await ctx.channel.clone()
    await ctx.channel.delete()
    await new_channel.edit(position=channel_position)
    embed = discord.Embed(title="💣 Channel Nuked", description="This channel has been nuked and recreated", color=discord.Color.orange())
    await new_channel.send(embed=embed)

@bot.command(name='roleadd')
@commands.has_permissions(manage_roles=True)
async def roleadd(ctx, member: discord.Member, role: discord.Role):
    try:
        await member.add_roles(role)
        embed = discord.Embed(title="➕ Role Added", color=discord.Color.green())
        embed.add_field(name="User", value=member.mention, inline=True)
        embed.add_field(name="Role", value=role.mention, inline=True)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Failed to add role: {str(e)}")

@bot.command(name='roleremove')
@commands.has_permissions(manage_roles=True)
async def roleremove(ctx, member: discord.Member, role: discord.Role):
    try:
        await member.remove_roles(role)
        embed = discord.Embed(title="➖ Role Removed", color=discord.Color.orange())
        embed.add_field(name="User", value=member.mention, inline=True)
        embed.add_field(name="Role", value=role.mention, inline=True)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Failed to remove role: {str(e)}")

@bot.command(name='clearwarnings')
@commands.has_permissions(administrator=True)
async def clearwarnings(ctx, member: discord.Member):
    embed = discord.Embed(title="🗑️ Warnings Cleared", color=discord.Color.green())
    embed.add_field(name="User", value=member.mention, inline=True)
    embed.add_field(name="Moderator", value=ctx.author.mention, inline=True)
    await ctx.send(embed=embed)

@bot.command(name='userinfo')
async def userinfo(ctx, member: discord.Member = None):
    member = member or ctx.author
    embed = discord.Embed(title=f"👤 User Info: {member.name}", color=member.color)
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="ID", value=member.id, inline=True)
    embed.add_field(name="Nickname", value=member.nick or "None", inline=True)
    embed.add_field(name="Account Created", value=member.created_at.strftime("%Y-%m-%d"), inline=True)
    if hasattr(member, 'joined_at') and member.joined_at:
        embed.add_field(name="Joined Server", value=member.joined_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="Roles", value=f"{len(member.roles)} roles", inline=True)
    await ctx.send(embed=embed)

@bot.command(name='serverinfo')
async def serverinfo(ctx):
    guild = ctx.guild
    embed = discord.Embed(title=f"🏰 Server Info: {guild.name}", color=discord.Color.blue())
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    embed.add_field(name="Owner", value=guild.owner.mention if guild.owner else "Unknown", inline=True)
    embed.add_field(name="Members", value=guild.member_count, inline=True)
    embed.add_field(name="Created", value=guild.created_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="Channels", value=len(guild.channels), inline=True)
    embed.add_field(name="Roles", value=len(guild.roles), inline=True)
    embed.add_field(name="Boost Level", value=guild.premium_tier, inline=True)
    await ctx.send(embed=embed)

@bot.command(name='tempban')
@commands.has_permissions(ban_members=True)
async def tempban(ctx, member: discord.Member, duration: int, *, reason="Temporary ban"):
    try:
        await member.ban(reason=f"Temp ban by {ctx.author}: {reason}")
        embed = discord.Embed(title="⏰ Temporary Ban", color=discord.Color.red())
        embed.add_field(name="User", value=member.mention, inline=True)
        embed.add_field(name="Duration", value=f"{duration} minutes", inline=True)
        embed.add_field(name="Reason", value=reason, inline=False)
        await ctx.send(embed=embed)
        await ctx.send(f"⚠️ Note: Auto-unban not implemented. Please manually unban after {duration} minutes.")
    except Exception as e:
        await ctx.send(f"❌ Failed to temp ban: {str(e)}")

@bot.command(name='unban')
@commands.has_permissions(ban_members=True)
async def unban(ctx, user_id: int):
    try:
        user = await bot.fetch_user(user_id)
        await ctx.guild.unban(user)
        embed = discord.Embed(title="✅ User Unbanned", color=discord.Color.green())
        embed.add_field(name="User", value=f"{user.name} ({user.id})", inline=True)
        embed.add_field(name="Moderator", value=ctx.author.mention, inline=True)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Failed to unban: {str(e)}")

@bot.command(name='banlist')
@commands.has_permissions(ban_members=True)
async def banlist(ctx):
    try:
        bans = [entry async for entry in ctx.guild.bans(limit=20)]
        if not bans:
            await ctx.send("✅ No banned users")
            return
        embed = discord.Embed(title="📋 Ban List", color=discord.Color.red())
        ban_text = "\n".join([f"{i+1}. {ban.user.name} ({ban.user.id})" for i, ban in enumerate(bans[:20])])
        embed.description = ban_text
        embed.set_footer(text=f"Showing {len(bans)} bans")
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Failed to fetch ban list: {str(e)}")

@bot.command(name='addrole')
@commands.has_permissions(manage_roles=True)
async def addrole(ctx, role_name: str, color: str = "default"):
    try:
        color_map = {"red": discord.Color.red(), "blue": discord.Color.blue(), "green": discord.Color.green(), "default": discord.Color.default()}
        role_color = color_map.get(color.lower(), discord.Color.default())
        role = await ctx.guild.create_role(name=role_name, color=role_color)
        embed = discord.Embed(title="🎭 Role Created", color=role_color)
        embed.add_field(name="Role Name", value=role.name, inline=True)
        embed.add_field(name="Role ID", value=role.id, inline=True)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Failed to create role: {str(e)}")

@bot.command(name='delrole')
@commands.has_permissions(manage_roles=True)
async def delrole(ctx, role: discord.Role):
    try:
        role_name = role.name
        await role.delete()
        embed = discord.Embed(title="🗑️ Role Deleted", color=discord.Color.red())
        embed.add_field(name="Role Name", value=role_name, inline=True)
        embed.add_field(name="Moderator", value=ctx.author.mention, inline=True)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Failed to delete role: {str(e)}")

@bot.command(name='announce')
@commands.has_permissions(administrator=True)
async def announce(ctx, *, message: str):
    embed = discord.Embed(title="📢 Server Announcement", description=message, color=discord.Color.gold())
    embed.set_footer(text=f"Announced by {ctx.author.name}")
    await ctx.send(embed=embed)

@bot.command(name='poll')
async def poll(ctx, question: str, *options):
    if len(options) < 2 or len(options) > 10:
        await ctx.send("❌ Please provide 2-10 options")
        return
    embed = discord.Embed(title="📊 Poll", description=question, color=discord.Color.blue())
    reactions = ['1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣', '6️⃣', '7️⃣', '8️⃣', '9️⃣', '🔟']
    for i, option in enumerate(options):
        embed.add_field(name=f"{reactions[i]} Option {i+1}", value=option, inline=False)
    msg = await ctx.send(embed=embed)
    for i in range(len(options)):
        await msg.add_reaction(reactions[i])

@bot.command(name='clear')
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int = 10):
    if amount < 1 or amount > 100:
        await ctx.send("❌ Amount must be between 1 and 100")
        return
    deleted = await ctx.channel.purge(limit=amount + 1)
    msg = await ctx.send(f"🗑️ Deleted {len(deleted)-1} messages")
    import asyncio
    await asyncio.sleep(3)
    await msg.delete()

@bot.command(name='activity')
@commands.has_permissions(moderate_members=True)
async def activity(ctx, member: discord.Member = None):
    member = member or ctx.author
    message_count = 0
    async for msg in ctx.channel.history(limit=1000):
        if msg.author == member:
            message_count += 1
    embed = discord.Embed(title="📈 User Activity", color=discord.Color.blue())
    embed.add_field(name="User", value=member.mention, inline=True)
    embed.add_field(name="Messages (last 1000)", value=str(message_count), inline=True)
    await ctx.send(embed=embed)

@bot.command(name='help')
async def help_command(ctx, category: str = None):
    if not category:
        embed = discord.Embed(title="🤖 Discord Moderation Bot - Help Menu", description="Use `.help <category>` for detailed commands", color=discord.Color.blue())
        embed.add_field(name="📂 Categories", value="• basic\n• ai\n• mass\n• server\n• role\n• info\n• advanced", inline=False)
        embed.add_field(name="Example", value="`.help ai` - Show AI moderation commands", inline=False)
        embed.set_footer(text="🛡️ AI-Powered Moderation System | 35+ Commands")
        await ctx.send(embed=embed)
        return
    
    category = category.lower()
    embeds = {
        "basic": discord.Embed(title="🔨 Basic Moderation Commands", color=discord.Color.red()).add_field(name="Commands", value="`.ban <user> [reason]` - Ban member\n`.kick <user> [reason]` - Kick member\n`.mute <user> [min] [reason]` - Timeout member\n`.unmute <user>` - Remove timeout\n`.warn <user> <reason>` - Warn member\n`.tempban <user> <min> [reason]` - Temporary ban\n`.unban <userid>` - Unban user\n`.purge <amount>` - Delete messages\n`.clear <amount>` - Clear messages\n`.slowmode <sec>` - Set slowmode", inline=False),
        
        "ai": discord.Embed(title="🤖 AI-Powered Commands", color=discord.Color.purple()).add_field(name="Commands", value="`.analyze <text>` - Analyze content sentiment\n`.checkprofile <user>` - Check user profile risk\n`.scanhistory <user> [limit]` - Scan message history\n`.sentiment <text>` - Analyze sentiment\n`.checkspam <text>` - Check for spam\n`.checklink <url>` - Check link safety\n`.antiraid` - Detect raid patterns\n`.serverhealth` - Analyze server health\n`.suggest <context>` - Get AI moderation suggestion\n`.detectlang <text>` - Detect language", inline=False),
        
        "mass": discord.Embed(title="⚡ Mass Moderation Commands", color=discord.Color.orange()).add_field(name="Commands", value="`.massban <users...>` - Ban multiple users\n`.masskick <users...>` - Kick multiple users\n`.lockall` - Lock all channels\n`.unlockall` - Unlock all channels\n`.nuke` - Recreate current channel\n`.clearwarnings <user>` - Clear user warnings\n`.banlist` - Show banned users", inline=False),
        
        "server": discord.Embed(title="🏰 Server Management", color=discord.Color.green()).add_field(name="Commands", value="`.lock` - Lock channel\n`.unlock` - Unlock channel\n`.announce <msg>` - Server announcement\n`.poll <question> <options...>` - Create poll\n`.activity <user>` - Check user activity", inline=False),
        
        "role": discord.Embed(title="🎭 Role Management", color=discord.Color.gold()).add_field(name="Commands", value="`.roleadd <user> <role>` - Add role to user\n`.roleremove <user> <role>` - Remove role\n`.nickname <user> <nick>` - Change nickname\n`.addrole <name> [color]` - Create new role\n`.delrole <role>` - Delete role", inline=False),
        
        "info": discord.Embed(title="ℹ️ Information Commands", color=discord.Color.blue()).add_field(name="Commands", value="`.userinfo [user]` - Show user info\n`.serverinfo` - Show server info\n`.banlist` - List banned users\n`.activity <user>` - User activity stats", inline=False),
        
        "advanced": discord.Embed(title="⚙️ Advanced Features", color=discord.Color.dark_blue()).add_field(name="Features", value="• **Auto-Moderation**: AI automatically detects and removes inappropriate content\n• **Smart Detection**: Toxicity, spam, and raid detection\n• **Profile Analysis**: Risk assessment for suspicious users\n• **Link Safety**: Automatic URL safety checking\n• **Language Detection**: Multi-language support\n• **Server Health**: Real-time server metrics", inline=False)
    }
    
    if category in embeds:
        embeds[category].set_footer(text="Use .help to see all categories")
        await ctx.send(embed=embeds[category])
    else:
        await ctx.send(f"❌ Category '{category}' not found. Use `.help` to see all categories.")

@ban.error
@kick.error
@mute.error
@unmute.error
@warn.error
@purge.error
@lock.error
@unlock.error
@slowmode.error
async def command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ You don't have permission to use this command.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("❌ Missing required argument. Use `.help` for command usage.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("❌ Invalid argument provided. Use `.help` for command usage.")
    else:
        await ctx.send(f"❌ An error occurred: {str(error)}")

if __name__ == "__main__":
    TOKEN = os.getenv("DISCORD_BOT_TOKEN")
    if not TOKEN:
        print("Error: DISCORD_BOT_TOKEN not found in environment variables")
        exit(1)
    bot.run(TOKEN)
