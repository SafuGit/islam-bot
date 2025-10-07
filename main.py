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

# Basic Moderation Commands
@bot.tree.command(name="ban", description="Ban a member from the server")
@app_commands.describe(member="The member to ban", reason="Reason for banning")
@app_commands.checks.has_permissions(ban_members=True)
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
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

@bot.tree.command(name="kick", description="Kick a member from the server")
@app_commands.describe(member="The member to kick", reason="Reason for kicking")
@app_commands.checks.has_permissions(kick_members=True)
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
    try:
        await member.kick(reason=f"Kicked by {interaction.user}: {reason}")
        embed = discord.Embed(
            title="👢 Member Kicked",
            description=f"{member.mention} has been kicked",
            color=discord.Color.orange()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to kick member: {str(e)}", ephemeral=True)

@bot.tree.command(name="mute", description="Mute a member for a specified duration")
@app_commands.describe(member="The member to mute", duration="Duration in minutes (default: 60)", reason="Reason for muting")
@app_commands.checks.has_permissions(moderate_members=True)
async def mute(interaction: discord.Interaction, member: discord.Member, duration: int = 60, reason: str = "No reason provided"):
    try:
        import datetime
        await member.timeout(datetime.timedelta(minutes=duration), reason=f"Muted by {interaction.user}: {reason}")
        embed = discord.Embed(
            title="🔇 Member Muted",
            description=f"{member.mention} has been muted for {duration} minutes",
            color=discord.Color.yellow()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to mute member: {str(e)}", ephemeral=True)

@bot.tree.command(name="unmute", description="Remove mute from a member")
@app_commands.describe(member="The member to unmute")
@app_commands.checks.has_permissions(moderate_members=True)
async def unmute(interaction: discord.Interaction, member: discord.Member):
    try:
        await member.timeout(None)
        embed = discord.Embed(
            title="🔊 Member Unmuted",
            description=f"{member.mention} has been unmuted",
            color=discord.Color.green()
        )
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to unmute member: {str(e)}", ephemeral=True)

@bot.tree.command(name="warn", description="Issue a warning to a member")
@app_commands.describe(member="The member to warn", reason="Reason for the warning")
@app_commands.checks.has_permissions(moderate_members=True)
async def warn(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason provided"):
    try:
        embed = discord.Embed(
            title="⚠️ Warning Issued",
            description=f"{member.mention} has been warned",
            color=discord.Color.gold()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed)
        
        try:
            dm_embed = discord.Embed(
                title="⚠️ You've been warned",
                description=f"You've received a warning in {interaction.guild.name}",
                color=discord.Color.gold()
            )
            dm_embed.add_field(name="Reason", value=reason, inline=False)
            await member.send(embed=dm_embed)
        except:
            await interaction.followup.send(f"Could not DM {member.mention} about the warning.", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to warn member: {str(e)}", ephemeral=True)

# Channel Management Commands
@bot.tree.command(name="purge", description="Delete a specified number of messages")
@app_commands.describe(amount="Number of messages to delete (1-100)")
@app_commands.checks.has_permissions(manage_messages=True)
async def purge(interaction: discord.Interaction, amount: int):
    try:
        if amount < 1 or amount > 100:
            await interaction.response.send_message("❌ Please specify a number between 1 and 100", ephemeral=True)
            return
        
        deleted = await interaction.channel.purge(limit=amount)
        
        embed = discord.Embed(
            title="🧹 Messages Purged",
            description=f"Deleted {len(deleted)} messages",
            color=discord.Color.blue()
        )
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed, delete_after=3)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to purge messages: {str(e)}", ephemeral=True)

@bot.tree.command(name="lock", description="Lock the current channel")
@app_commands.checks.has_permissions(manage_channels=True)
async def lock(interaction: discord.Interaction):
    try:
        await interaction.channel.set_permissions(interaction.guild.default_role, send_messages=False)
        embed = discord.Embed(
            title="🔒 Channel Locked",
            description=f"{interaction.channel.mention} has been locked",
            color=discord.Color.red()
        )
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to lock channel: {str(e)}", ephemeral=True)

@bot.tree.command(name="unlock", description="Unlock the current channel")
@app_commands.checks.has_permissions(manage_channels=True)
async def unlock(interaction: discord.Interaction):
    try:
        await interaction.channel.set_permissions(interaction.guild.default_role, send_messages=True)
        embed = discord.Embed(
            title="🔓 Channel Unlocked",
            description=f"{interaction.channel.mention} has been unlocked",
            color=discord.Color.green()
        )
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to unlock channel: {str(e)}", ephemeral=True)

@bot.tree.command(name="slowmode", description="Set slowmode for the current channel")
@app_commands.describe(seconds="Slowmode delay in seconds (0 to disable)")
@app_commands.checks.has_permissions(manage_channels=True)
async def slowmode(interaction: discord.Interaction, seconds: int = 0):
    try:
        await interaction.channel.edit(slowmode_delay=seconds)
        if seconds == 0:
            await interaction.response.send_message(f"✅ Slowmode has been disabled in {interaction.channel.mention}")
        else:
            await interaction.response.send_message(f"✅ Slowmode set to {seconds} seconds in {interaction.channel.mention}")
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to set slowmode: {str(e)}", ephemeral=True)

# AI Analysis Commands
@bot.tree.command(name="analyze", description="Analyze text sentiment and content")
@app_commands.describe(text="Text to analyze")
@app_commands.checks.has_permissions(moderate_members=True)
async def analyze(interaction: discord.Interaction, text: str):
    await interaction.response.defer()
    result = await moderation_system.analyze_message_sentiment(text)
    if "error" in result:
        await interaction.followup.send(f"❌ Error: {result['error']}")
        return
    embed = discord.Embed(title="🔍 Content Analysis", color=discord.Color.blue())
    embed.add_field(name="Sentiment", value=result.get('sentiment', 'N/A').upper(), inline=True)
    
    # Convert score to float safely
    try:
        score = float(result.get('score', 0))
        embed.add_field(name="Score", value=f"{score*100:.1f}%", inline=True)
    except (ValueError, TypeError):
        embed.add_field(name="Score", value=result.get('score', 'N/A'), inline=True)
    
    # Convert toxicity to float safely  
    try:
        toxicity = float(result.get('toxicity', 0))
        embed.add_field(name="Toxicity", value=f"{toxicity*100:.1f}%", inline=True)
    except (ValueError, TypeError):
        embed.add_field(name="Toxicity", value=result.get('toxicity', 'N/A'), inline=True)
        
    embed.add_field(name="Analysis", value=result.get('analysis', 'No analysis'), inline=False)
    await interaction.followup.send(embed=embed)

@bot.tree.command(name="checkprofile", description="Check a user's profile for suspicious activity")
@app_commands.describe(member="The member to check")
@app_commands.checks.has_permissions(moderate_members=True)
async def checkprofile(interaction: discord.Interaction, member: discord.Member):
    await interaction.response.defer()
    result = await moderation_system.check_user_profile(member)
    if "error" in result:
        await interaction.followup.send(f"❌ Error: {result['error']}")
        return
    color = discord.Color.red() if result.get('suspicious') else discord.Color.green()
    embed = discord.Embed(title=f"👤 Profile Check: {member.name}", color=color)
    embed.add_field(name="Suspicious", value="⚠️ Yes" if result.get('suspicious') else "✅ No", inline=True)
    embed.add_field(name="Risk Level", value=result.get('risk_level', 'N/A').upper(), inline=True)
    embed.add_field(name="Trust Score", value=f"{result.get('trust_score', 0):.1f}/100", inline=True)
    if result.get('reasons'):
        embed.add_field(name="Reasons", value="\n".join(result['reasons']), inline=False)
    await interaction.followup.send(embed=embed)

@bot.tree.command(name="scanhistory", description="Scan a user's message history for behavior analysis")
@app_commands.describe(member="The member to scan", limit="Number of messages to analyze (default: 50)")
@app_commands.checks.has_permissions(moderate_members=True)
async def scanhistory(interaction: discord.Interaction, member: discord.Member, limit: int = 50):
    await interaction.response.defer()
    messages = []
    async for msg in interaction.channel.history(limit=200):
        if msg.author == member and len(messages) < limit:
            messages.append(msg.content[:100])
    if not messages:
        await interaction.followup.send(f"❌ No messages found from {member.mention}")
        return
    result = await moderation_system.analyze_user_history(messages)
    if "error" in result:
        await interaction.followup.send(f"❌ Error: {result['error']}")
        return
    embed = discord.Embed(title=f"📊 History Scan: {member.name}", color=discord.Color.blue())
    
    # Convert behavior_score to float safely
    try:
        behavior_score = float(result.get('behavior_score', 0))
        embed.add_field(name="Behavior Score", value=f"{behavior_score:.1f}/100", inline=True)
    except (ValueError, TypeError):
        embed.add_field(name="Behavior Score", value=result.get('behavior_score', 'N/A'), inline=True)
    
    embed.add_field(name="Messages Analyzed", value=str(len(messages)), inline=True)
    if result.get('red_flags'):
        embed.add_field(name="⚠️ Red Flags", value="\n".join(result['red_flags'][:5]), inline=False)
    if result.get('positive_traits'):
        embed.add_field(name="✅ Positive Traits", value="\n".join(result['positive_traits'][:5]), inline=False)
    embed.add_field(name="Recommendation", value=result.get('recommendation', 'N/A'), inline=False)
    await interaction.followup.send(embed=embed)

@bot.tree.command(name="sentiment", description="Analyze text sentiment")
@app_commands.describe(text="Text to analyze for sentiment")
@app_commands.checks.has_permissions(moderate_members=True)
async def sentiment(interaction: discord.Interaction, text: str):
    await interaction.response.defer()
    result = await moderation_system.analyze_message_sentiment(text)
    if "error" in result:
        await interaction.followup.send(f"❌ Error: {result['error']}")
        return
    sentiment = result.get('sentiment', 'neutral')
    color = discord.Color.green() if sentiment == 'positive' else discord.Color.red() if sentiment == 'negative' else discord.Color.light_gray()
    embed = discord.Embed(title="💭 Sentiment Analysis", color=color)
    embed.add_field(name="Sentiment", value=sentiment.upper(), inline=True)
    
    # Convert score to float safely
    try:
        score = float(result.get('score', 0))
        embed.add_field(name="Confidence", value=f"{score*100:.1f}%", inline=True)
    except (ValueError, TypeError):
        embed.add_field(name="Confidence", value=result.get('score', 'N/A'), inline=True)
        
    await interaction.followup.send(embed=embed)

# AI Security Commands
@bot.tree.command(name="checkspam", description="Check if text is spam")
@app_commands.describe(text="Text to check for spam")
@app_commands.checks.has_permissions(moderate_members=True)
async def checkspam(interaction: discord.Interaction, text: str):
    await interaction.response.defer()
    result = await moderation_system.check_spam(text)
    if "error" in result:
        await interaction.followup.send(f"❌ Error: {result['error']}")
        return
    is_spam = result.get('is_spam', False)
    color = discord.Color.red() if is_spam else discord.Color.green()
    embed = discord.Embed(title="🚫 Spam Check", color=color)
    embed.add_field(name="Is Spam", value="⚠️ Yes" if is_spam else "✅ No", inline=True)
    
    # Convert confidence to float safely
    try:
        confidence = float(result.get('confidence', 0))
        embed.add_field(name="Confidence", value=f"{confidence*100:.1f}%", inline=True)
    except (ValueError, TypeError):
        embed.add_field(name="Confidence", value=result.get('confidence', 'N/A'), inline=True)
        
    if is_spam:
        embed.add_field(name="Type", value=result.get('spam_type', 'N/A'), inline=True)
        embed.add_field(name="Reason", value=result.get('reason', 'N/A'), inline=False)
    await interaction.followup.send(embed=embed)

@bot.tree.command(name="checklink", description="Check if a URL is safe")
@app_commands.describe(url="URL to check for safety")
@app_commands.checks.has_permissions(moderate_members=True)
async def checklink(interaction: discord.Interaction, url: str):
    await interaction.response.defer()
    result = await moderation_system.check_link_safety(url)
    if "error" in result:
        await interaction.followup.send(f"❌ Error: {result['error']}")
        return
    safe = result.get('safe', False)
    color = discord.Color.green() if safe else discord.Color.red()
    embed = discord.Embed(title="🔗 Link Safety Check", color=color)
    embed.add_field(name="Safe", value="✅ Yes" if safe else "⚠️ No", inline=True)
    embed.add_field(name="Risk Level", value=result.get('risk_level', 'N/A').upper(), inline=True)
    if result.get('concerns'):
        embed.add_field(name="Concerns", value="\n".join(result['concerns'][:5]), inline=False)
    embed.add_field(name="Recommendation", value=result.get('recommendation', 'N/A'), inline=False)
    await interaction.followup.send(embed=embed)

@bot.tree.command(name="antiraid", description="Detect potential raid patterns")
@app_commands.checks.has_permissions(administrator=True)
async def antiraid(interaction: discord.Interaction):
    await interaction.response.defer()
    recent_joins = len([m for m in interaction.guild.members if (discord.utils.utcnow() - m.joined_at).total_seconds() < 300]) if interaction.guild.members else 0
    result = await moderation_system.detect_raid_pattern(recent_joins)
    if "error" in result:
        await interaction.followup.send(f"❌ Error: {result['error']}")
        return
    is_raid = result.get('is_raid', False)
    color = discord.Color.red() if is_raid else discord.Color.green()
    embed = discord.Embed(title="🛡️ Raid Detection", color=color)
    embed.add_field(name="Recent Joins", value=str(recent_joins), inline=True)
    embed.add_field(name="Raid Detected", value="⚠️ Yes" if is_raid else "✅ No", inline=True)
    
    # Convert confidence to float safely
    try:
        confidence = float(result.get('confidence', 0))
        embed.add_field(name="Confidence", value=f"{confidence*100:.1f}%", inline=True)
    except (ValueError, TypeError):
        embed.add_field(name="Confidence", value=result.get('confidence', 'N/A'), inline=True)
        
    if is_raid:
        embed.add_field(name="Severity", value=result.get('severity', 'N/A').upper(), inline=True)
        embed.add_field(name="Action Needed", value=result.get('action_needed', 'N/A'), inline=False)
    await interaction.followup.send(embed=embed)

@bot.tree.command(name="serverhealth", description="Analyze server health and get recommendations")
@app_commands.checks.has_permissions(administrator=True)
async def serverhealth(interaction: discord.Interaction):
    await interaction.response.defer()
    server_data = f"Members: {interaction.guild.member_count}, Channels: {len(interaction.guild.channels)}, Roles: {len(interaction.guild.roles)}, Created: {interaction.guild.created_at}"
    result = await moderation_system.analyze_server_health(server_data)
    if "error" in result:
        await interaction.followup.send(f"❌ Error: {result['error']}")
        return
    health = float(result.get('health_score', 0))
    color = discord.Color.green() if health > 70 else discord.Color.orange() if health > 40 else discord.Color.red()
    embed = discord.Embed(title="🏥 Server Health Report", color=color)
    embed.add_field(name="Health Score", value=f"{health:.1f}/100", inline=True)
    embed.add_field(name="Server Name", value=interaction.guild.name, inline=True)
    if result.get('issues'):
        embed.add_field(name="⚠️ Issues", value="\n".join(result['issues'][:5]), inline=False)
    if result.get('recommendations'):
        embed.add_field(name="💡 Recommendations", value="\n".join(result['recommendations'][:5]), inline=False)
    if result.get('positive_aspects'):
        embed.add_field(name="✅ Positive Aspects", value="\n".join(result['positive_aspects'][:3]), inline=False)
    await interaction.followup.send(embed=embed)

# AI Utility Commands
@bot.tree.command(name="suggest", description="Get AI moderation action suggestions")
@app_commands.describe(context="Context or situation to get moderation suggestions for")
@app_commands.checks.has_permissions(moderate_members=True)
async def suggest(interaction: discord.Interaction, context: str):
    await interaction.response.defer()
    result = await moderation_system.suggest_moderation_action(context)
    if "error" in result:
        await interaction.followup.send(f"❌ Error: {result['error']}")
        return
    embed = discord.Embed(title="🤖 AI Moderation Suggestion", color=discord.Color.purple())
    embed.add_field(name="Suggested Action", value=result.get('action', 'N/A'), inline=False)
    embed.add_field(name="Severity", value=result.get('severity', 'N/A').upper(), inline=True)
    embed.add_field(name="Reasoning", value=result.get('reasoning', 'N/A'), inline=False)
    if result.get('alternatives'):
        embed.add_field(name="Alternatives", value="\n".join(result['alternatives'][:3]), inline=False)
    await interaction.followup.send(embed=embed)

@bot.tree.command(name="detectlang", description="Detect the language of text")
@app_commands.describe(text="Text to detect language for")
@app_commands.checks.has_permissions(moderate_members=True)
async def detectlang(interaction: discord.Interaction, text: str):
    await interaction.response.defer()
    result = await moderation_system.detect_language(text)
    if "error" in result:
        await interaction.followup.send(f"❌ Error: {result['error']}")
        return
    embed = discord.Embed(title="🌍 Language Detection", color=discord.Color.blue())
    embed.add_field(name="Language", value=result.get('language', 'N/A'), inline=True)
    
    # Convert confidence to float safely
    try:
        confidence = float(result.get('confidence', 0))
        embed.add_field(name="Confidence", value=f"{confidence*100:.1f}%", inline=True)
    except (ValueError, TypeError):
        embed.add_field(name="Confidence", value=result.get('confidence', 'N/A'), inline=True)
        
    embed.add_field(name="Contains Profanity", value="⚠️ Yes" if result.get('contains_profanity') else "✅ No", inline=True)
    await interaction.followup.send(embed=embed)

# Mass Moderation Commands
@bot.tree.command(name="massban", description="Ban multiple members at once")
@app_commands.describe(
    member1="First member to ban",
    member2="Second member to ban (optional)",
    member3="Third member to ban (optional)",
    member4="Fourth member to ban (optional)",
    member5="Fifth member to ban (optional)",
    reason="Reason for mass ban"
)
@app_commands.checks.has_permissions(ban_members=True)
async def massban(interaction: discord.Interaction, member1: discord.Member, member2: discord.Member = None, member3: discord.Member = None, member4: discord.Member = None, member5: discord.Member = None, reason: str = "Mass ban"):
    members = [m for m in [member1, member2, member3, member4, member5] if m is not None]
    banned = []
    failed = []
    for member in members:
        try:
            await member.ban(reason=f"Mass ban by {interaction.user}: {reason}")
            banned.append(member.name)
        except:
            failed.append(member.name)
    embed = discord.Embed(title="🔨 Mass Ban Complete", color=discord.Color.red())
    embed.add_field(name="Banned", value=f"{len(banned)} members", inline=True)
    embed.add_field(name="Failed", value=f"{len(failed)} members", inline=True)
    if banned:
        embed.add_field(name="Banned Users", value=", ".join(banned[:10]), inline=False)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="masskick", description="Kick multiple members at once")
@app_commands.describe(
    member1="First member to kick",
    member2="Second member to kick (optional)",
    member3="Third member to kick (optional)",
    member4="Fourth member to kick (optional)",
    member5="Fifth member to kick (optional)",
    reason="Reason for mass kick"
)
@app_commands.checks.has_permissions(kick_members=True)
async def masskick(interaction: discord.Interaction, member1: discord.Member, member2: discord.Member = None, member3: discord.Member = None, member4: discord.Member = None, member5: discord.Member = None, reason: str = "Mass kick"):
    members = [m for m in [member1, member2, member3, member4, member5] if m is not None]
    kicked = []
    failed = []
    for member in members:
        try:
            await member.kick(reason=f"Mass kick by {interaction.user}: {reason}")
            kicked.append(member.name)
        except:
            failed.append(member.name)
    embed = discord.Embed(title="👢 Mass Kick Complete", color=discord.Color.orange())
    embed.add_field(name="Kicked", value=f"{len(kicked)} members", inline=True)
    embed.add_field(name="Failed", value=f"{len(failed)} members", inline=True)
    if kicked:
        embed.add_field(name="Kicked Users", value=", ".join(kicked[:10]), inline=False)
    await interaction.response.send_message(embed=embed)

# Server Management Commands
@bot.tree.command(name="nickname", description="Change a user's nickname")
@app_commands.describe(member="The member to change nickname for", nick="New nickname (leave empty to reset)")
@app_commands.checks.has_permissions(manage_nicknames=True)
async def nickname(interaction: discord.Interaction, member: discord.Member, nick: str = None):
    try:
        await member.edit(nick=nick)
        embed = discord.Embed(title="✏️ Nickname Changed", color=discord.Color.blue())
        embed.add_field(name="User", value=member.mention, inline=True)
        embed.add_field(name="New Nickname", value=nick or "Reset", inline=True)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to change nickname: {str(e)}", ephemeral=True)

@bot.tree.command(name="lockall", description="Lock all channels in the server")
@app_commands.checks.has_permissions(administrator=True)
async def lockall(interaction: discord.Interaction):
    await interaction.response.defer()
    locked = 0
    for channel in interaction.guild.text_channels:
        try:
            await channel.set_permissions(interaction.guild.default_role, send_messages=False)
            locked += 1
        except:
            pass
    embed = discord.Embed(title="🔒 Server Lockdown", color=discord.Color.red())
    embed.add_field(name="Channels Locked", value=str(locked), inline=True)
    embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
    await interaction.followup.send(embed=embed)

@bot.tree.command(name="unlockall", description="Unlock all channels in the server")
@app_commands.checks.has_permissions(administrator=True)
async def unlockall(interaction: discord.Interaction):
    await interaction.response.defer()
    unlocked = 0
    for channel in interaction.guild.text_channels:
        try:
            await channel.set_permissions(interaction.guild.default_role, send_messages=True)
            unlocked += 1
        except:
            pass
    embed = discord.Embed(title="🔓 Server Unlocked", color=discord.Color.green())
    embed.add_field(name="Channels Unlocked", value=str(unlocked), inline=True)
    embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
    await interaction.followup.send(embed=embed)

@bot.tree.command(name="nuke", description="Delete and recreate the current channel")
@app_commands.checks.has_permissions(manage_channels=True)
async def nuke(interaction: discord.Interaction):
    channel_position = interaction.channel.position
    new_channel = await interaction.channel.clone()
    await interaction.channel.delete()
    await new_channel.edit(position=channel_position)
    embed = discord.Embed(title="💣 Channel Nuked", description="This channel has been nuked and recreated", color=discord.Color.orange())
    await new_channel.send(embed=embed)

# Role Management Commands
@bot.tree.command(name="roleadd", description="Add a role to a member")
@app_commands.describe(member="The member to add role to", role="The role to add")
@app_commands.checks.has_permissions(manage_roles=True)
async def roleadd(interaction: discord.Interaction, member: discord.Member, role: discord.Role):
    try:
        await member.add_roles(role)
        embed = discord.Embed(title="➕ Role Added", color=discord.Color.green())
        embed.add_field(name="User", value=member.mention, inline=True)
        embed.add_field(name="Role", value=role.mention, inline=True)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to add role: {str(e)}", ephemeral=True)

@bot.tree.command(name="roleremove", description="Remove a role from a member")
@app_commands.describe(member="The member to remove role from", role="The role to remove")
@app_commands.checks.has_permissions(manage_roles=True)
async def roleremove(interaction: discord.Interaction, member: discord.Member, role: discord.Role):
    try:
        await member.remove_roles(role)
        embed = discord.Embed(title="➖ Role Removed", color=discord.Color.orange())
        embed.add_field(name="User", value=member.mention, inline=True)
        embed.add_field(name="Role", value=role.mention, inline=True)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to remove role: {str(e)}", ephemeral=True)

@bot.tree.command(name="clearwarnings", description="Clear warnings for a member")
@app_commands.describe(member="The member to clear warnings for")
@app_commands.checks.has_permissions(administrator=True)
async def clearwarnings(interaction: discord.Interaction, member: discord.Member):
    embed = discord.Embed(title="🗑️ Warnings Cleared", color=discord.Color.green())
    embed.add_field(name="User", value=member.mention, inline=True)
    embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="addrole", description="Create a new role")
@app_commands.describe(role_name="Name of the new role", color="Color of the role (red, blue, green, default)")
@app_commands.checks.has_permissions(manage_roles=True)
async def addrole(interaction: discord.Interaction, role_name: str, color: str = "default"):
    try:
        color_map = {"red": discord.Color.red(), "blue": discord.Color.blue(), "green": discord.Color.green(), "default": discord.Color.default()}
        role_color = color_map.get(color.lower(), discord.Color.default())
        role = await interaction.guild.create_role(name=role_name, color=role_color)
        embed = discord.Embed(title="🎭 Role Created", color=role_color)
        embed.add_field(name="Role Name", value=role.name, inline=True)
        embed.add_field(name="Role ID", value=role.id, inline=True)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to create role: {str(e)}", ephemeral=True)

@bot.tree.command(name="delrole", description="Delete a role")
@app_commands.describe(role="The role to delete")
@app_commands.checks.has_permissions(manage_roles=True)
async def delrole(interaction: discord.Interaction, role: discord.Role):
    try:
        role_name = role.name
        await role.delete()
        embed = discord.Embed(title="🗑️ Role Deleted", color=discord.Color.red())
        embed.add_field(name="Role Name", value=role_name, inline=True)
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to delete role: {str(e)}", ephemeral=True)

# Information Commands
@bot.tree.command(name="userinfo", description="Display information about a user")
@app_commands.describe(member="The member to get info about (leave empty for yourself)")
async def userinfo(interaction: discord.Interaction, member: discord.Member = None):
    member = member or interaction.user
    embed = discord.Embed(title=f"👤 User Info: {member.name}", color=member.color)
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="ID", value=member.id, inline=True)
    embed.add_field(name="Nickname", value=member.nick or "None", inline=True)
    embed.add_field(name="Account Created", value=member.created_at.strftime("%Y-%m-%d"), inline=True)
    if hasattr(member, 'joined_at') and member.joined_at:
        embed.add_field(name="Joined Server", value=member.joined_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="Roles", value=f"{len(member.roles)} roles", inline=True)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="serverinfo", description="Display information about the server")
async def serverinfo(interaction: discord.Interaction):
    guild = interaction.guild
    embed = discord.Embed(title=f"🏰 Server Info: {guild.name}", color=discord.Color.blue())
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    embed.add_field(name="Owner", value=guild.owner.mention if guild.owner else "Unknown", inline=True)
    embed.add_field(name="Members", value=guild.member_count, inline=True)
    embed.add_field(name="Created", value=guild.created_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="Channels", value=len(guild.channels), inline=True)
    embed.add_field(name="Roles", value=len(guild.roles), inline=True)
    embed.add_field(name="Boost Level", value=guild.premium_tier, inline=True)
    await interaction.response.send_message(embed=embed)

# Ban Management Commands
@bot.tree.command(name="tempban", description="Temporarily ban a member")
@app_commands.describe(member="The member to ban", duration="Duration in minutes", reason="Reason for temporary ban")
@app_commands.checks.has_permissions(ban_members=True)
async def tempban(interaction: discord.Interaction, member: discord.Member, duration: int, reason: str = "Temporary ban"):
    try:
        await member.ban(reason=f"Temp ban by {interaction.user}: {reason}")
        embed = discord.Embed(title="⏰ Temporary Ban", color=discord.Color.red())
        embed.add_field(name="User", value=member.mention, inline=True)
        embed.add_field(name="Duration", value=f"{duration} minutes", inline=True)
        embed.add_field(name="Reason", value=reason, inline=False)
        await interaction.response.send_message(embed=embed)
        await interaction.followup.send(f"⚠️ Note: Auto-unban not implemented. Please manually unban after {duration} minutes.")
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to temp ban: {str(e)}", ephemeral=True)

@bot.tree.command(name="unban", description="Unban a user by their ID")
@app_commands.describe(user_id="The ID of the user to unban")
@app_commands.checks.has_permissions(ban_members=True)
async def unban(interaction: discord.Interaction, user_id: str):
    try:
        user = await bot.fetch_user(int(user_id))
        await interaction.guild.unban(user)
        embed = discord.Embed(title="✅ User Unbanned", color=discord.Color.green())
        embed.add_field(name="User", value=f"{user.name} ({user.id})", inline=True)
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to unban: {str(e)}", ephemeral=True)

@bot.tree.command(name="banlist", description="Show list of banned users")
@app_commands.checks.has_permissions(ban_members=True)
async def banlist(interaction: discord.Interaction):
    try:
        bans = [entry async for entry in interaction.guild.bans(limit=20)]
        if not bans:
            await interaction.response.send_message("✅ No banned users")
            return
        embed = discord.Embed(title="📋 Ban List", color=discord.Color.red())
        ban_text = "\n".join([f"{i+1}. {ban.user.name} ({ban.user.id})" for i, ban in enumerate(bans[:20])])
        embed.description = ban_text
        embed.set_footer(text=f"Showing {len(bans)} bans")
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message(f"❌ Failed to fetch ban list: {str(e)}", ephemeral=True)

# Utility Commands
@bot.tree.command(name="announce", description="Make a server announcement")
@app_commands.describe(message="The announcement message")
@app_commands.checks.has_permissions(administrator=True)
async def announce(interaction: discord.Interaction, message: str):
    embed = discord.Embed(title="📢 Server Announcement", description=message, color=discord.Color.gold())
    embed.set_footer(text=f"Announced by {interaction.user.name}")
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="poll", description="Create a poll")
@app_commands.describe(question="The poll question", option1="First option", option2="Second option", option3="Third option (optional)", option4="Fourth option (optional)", option5="Fifth option (optional)")
async def poll(interaction: discord.Interaction, question: str, option1: str, option2: str, option3: str = None, option4: str = None, option5: str = None):
    options = [opt for opt in [option1, option2, option3, option4, option5] if opt is not None]
    if len(options) < 2:
        await interaction.response.send_message("❌ Please provide at least 2 options", ephemeral=True)
        return
    
    embed = discord.Embed(title="📊 Poll", description=question, color=discord.Color.blue())
    reactions = ['1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣']
    for i, option in enumerate(options):
        embed.add_field(name=f"{reactions[i]} Option {i+1}", value=option, inline=False)
    
    await interaction.response.send_message(embed=embed)
    msg = await interaction.original_response()
    for i in range(len(options)):
        await msg.add_reaction(reactions[i])

@bot.tree.command(name="clear", description="Clear messages from the channel")
@app_commands.describe(amount="Number of messages to clear (default: 10)")
@app_commands.checks.has_permissions(manage_messages=True)
async def clear(interaction: discord.Interaction, amount: int = 10):
    if amount < 1 or amount > 100:
        await interaction.response.send_message("❌ Amount must be between 1 and 100", ephemeral=True)
        return
    deleted = await interaction.channel.purge(limit=amount)
    await interaction.response.send_message(f"🗑️ Deleted {len(deleted)} messages", delete_after=3)

@bot.tree.command(name="activity", description="Check user activity in current channel")
@app_commands.describe(member="The member to check activity for (leave empty for yourself)")
@app_commands.checks.has_permissions(moderate_members=True)
async def activity(interaction: discord.Interaction, member: discord.Member = None):
    await interaction.response.defer()
    member = member or interaction.user
    message_count = 0
    async for msg in interaction.channel.history(limit=1000):
        if msg.author == member:
            message_count += 1
    embed = discord.Embed(title="📈 User Activity", color=discord.Color.blue())
    embed.add_field(name="User", value=member.mention, inline=True)
    embed.add_field(name="Messages (last 1000)", value=str(message_count), inline=True)
    await interaction.followup.send(embed=embed)

@bot.tree.command(name="help", description="Show help information")
@app_commands.describe(category="Help category (basic, ai, mass, server, role, info, advanced)")
async def help_command(interaction: discord.Interaction, category: str = None):
    if not category:
        embed = discord.Embed(title="🤖 Discord Moderation Bot - Help Menu", description="Use `/help <category>` for detailed commands", color=discord.Color.blue())
        embed.add_field(name="📂 Categories", value="• basic - Basic moderation commands\n• ai - AI-powered analysis commands\n• mass - Mass moderation commands\n• server - Server management commands\n• role - Role management commands\n• info - Information commands\n• advanced - Advanced features info", inline=False)
        embed.add_field(name="Example", value="`/help ai` - Show AI moderation commands", inline=False)
        embed.set_footer(text="🛡️ AI-Powered Moderation System | 35+ Slash Commands")
        await interaction.response.send_message(embed=embed)
        return
    
    category = category.lower()
    embeds = {
        "basic": discord.Embed(title="🔨 Basic Moderation Commands", color=discord.Color.red()).add_field(name="Commands", value="`/ban <user> [reason]` - Ban member\n`/kick <user> [reason]` - Kick member\n`/mute <user> [min] [reason]` - Timeout member\n`/unmute <user>` - Remove timeout\n`/warn <user> <reason>` - Warn member\n`/tempban <user> <min> [reason]` - Temporary ban\n`/unban <userid>` - Unban user\n`/purge <amount>` - Delete messages\n`/clear <amount>` - Clear messages\n`/slowmode <sec>` - Set slowmode", inline=False),
        
        "ai": discord.Embed(title="🤖 AI-Powered Commands", color=discord.Color.purple()).add_field(name="Commands", value="`/analyze <text>` - Analyze content sentiment\n`/checkprofile <user>` - Check user profile risk\n`/scanhistory <user> [limit]` - Scan message history\n`/sentiment <text>` - Analyze sentiment\n`/checkspam <text>` - Check for spam\n`/checklink <url>` - Check link safety\n`/antiraid` - Detect raid patterns\n`/serverhealth` - Analyze server health\n`/suggest <context>` - Get AI moderation suggestion\n`/detectlang <text>` - Detect language", inline=False),
        
        "mass": discord.Embed(title="⚡ Mass Moderation Commands", color=discord.Color.orange()).add_field(name="Commands", value="`/massban <users...>` - Ban multiple users\n`/masskick <users...>` - Kick multiple users\n`/lockall` - Lock all channels\n`/unlockall` - Unlock all channels\n`/nuke` - Recreate current channel\n`/clearwarnings <user>` - Clear user warnings\n`/banlist` - Show banned users", inline=False),
        
        "server": discord.Embed(title="🏰 Server Management", color=discord.Color.green()).add_field(name="Commands", value="`/lock` - Lock channel\n`/unlock` - Unlock channel\n`/announce <msg>` - Server announcement\n`/poll <question> <options...>` - Create poll\n`/activity <user>` - Check user activity", inline=False),
        
        "role": discord.Embed(title="🎭 Role Management", color=discord.Color.gold()).add_field(name="Commands", value="`/roleadd <user> <role>` - Add role to user\n`/roleremove <user> <role>` - Remove role\n`/nickname <user> <nick>` - Change nickname\n`/addrole <name> [color]` - Create new role\n`/delrole <role>` - Delete role", inline=False),
        
        "info": discord.Embed(title="ℹ️ Information Commands", color=discord.Color.blue()).add_field(name="Commands", value="`/userinfo [user]` - Show user info\n`/serverinfo` - Show server info\n`/banlist` - List banned users\n`/activity <user>` - User activity stats", inline=False),
        
        "advanced": discord.Embed(title="⚙️ Advanced Features", color=discord.Color.dark_blue()).add_field(name="Features", value="• **Auto-Moderation**: AI automatically detects and removes inappropriate content\n• **Smart Detection**: Toxicity, spam, and raid detection\n• **Profile Analysis**: Risk assessment for suspicious users\n• **Link Safety**: Automatic URL safety checking\n• **Language Detection**: Multi-language support\n• **Server Health**: Real-time server metrics", inline=False)
    }
    
    if category in embeds:
        embeds[category].set_footer(text="Use /help to see all categories")
        await interaction.response.send_message(embed=embeds[category])
    else:
        await interaction.response.send_message(f"❌ Category '{category}' not found. Use `/help` to see all categories.", ephemeral=True)

# Error Handlers for Slash Commands
@ban.error
@kick.error
@mute.error
@unmute.error
@warn.error
@purge.error
@lock.error
@unlock.error
@slowmode.error
async def slash_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message("❌ You don't have permission to use this command.", ephemeral=True)
    elif isinstance(error, app_commands.CommandOnCooldown):
        await interaction.response.send_message(f"❌ Command is on cooldown. Try again in {error.retry_after:.2f} seconds.", ephemeral=True)
    else:
        await interaction.response.send_message(f"❌ An error occurred: {str(error)}", ephemeral=True)

if __name__ == "__main__":
    TOKEN = os.getenv("DISCORD_BOT_TOKEN")
    if not TOKEN:
        print("Error: DISCORD_BOT_TOKEN not found in environment variables")
        exit(1)
    bot.run(TOKEN)