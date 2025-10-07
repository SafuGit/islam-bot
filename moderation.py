import os
import discord
from dotenv import load_dotenv
from openai import AsyncOpenAI
import json

load_dotenv()

class ModerationSystem:
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.openai_client = None
        
        if self.openai_api_key:
            self.openai_client = AsyncOpenAI(api_key=self.openai_api_key)
            print("✅ AI Moderation system initialized with OpenAI")
        else:
            print("⚠️ OpenAI API key not found. AI moderation will be disabled.")
    
    async def check_message(self, message, bot):
        if not self.openai_client:
            return False
        
        if message.author.bot:
            return False
        
        if message.content.startswith('.'):
            return False
        
        try:
            content_to_check = message.content
            if not content_to_check or len(content_to_check.strip()) < 3:
                return False
            
            response = await self.openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a content moderation AI. Analyze the following message for inappropriate content including: hate speech, harassment, sexual content, violence, self-harm, spam, or any other harmful content. Respond with JSON in this exact format: {'is_inappropriate': boolean, 'severity': string (low/medium/high), 'reason': string, 'categories': list of strings}. Be strict but fair."
                    },
                    {
                        "role": "user",
                        "content": f"Analyze this message: {content_to_check}"
                    }
                ],
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content or "{}")
            
            if result.get('is_inappropriate', False):
                severity = result.get('severity', 'medium')
                reason = result.get('reason', 'Inappropriate content detected')
                categories = result.get('categories', [])
                
                try:
                    await message.delete()
                except:
                    pass
                
                embed = discord.Embed(
                    title="🛡️ AI Moderation Alert",
                    description=f"Message from {message.author.mention} was flagged and removed",
                    color=discord.Color.red() if severity == 'high' else discord.Color.orange()
                )
                embed.add_field(name="Severity", value=severity.upper(), inline=True)
                embed.add_field(name="Categories", value=", ".join(categories) if categories else "N/A", inline=True)
                embed.add_field(name="Reason", value=reason, inline=False)
                embed.set_footer(text="Powered by AI Content Moderation")
                
                await message.channel.send(embed=embed, delete_after=10)
                
                if message.guild.owner:
                    try:
                        log_embed = discord.Embed(
                            title="🚨 Moderation Log",
                            description=f"Inappropriate message detected",
                            color=discord.Color.red()
                        )
                        log_embed.add_field(name="Author", value=f"{message.author} ({message.author.id})", inline=False)
                        log_embed.add_field(name="Channel", value=message.channel.mention, inline=False)
                        log_embed.add_field(name="Content", value=content_to_check[:1000], inline=False)
                        log_embed.add_field(name="Severity", value=severity.upper(), inline=True)
                        log_embed.add_field(name="Categories", value=", ".join(categories) if categories else "N/A", inline=True)
                        
                        for channel in message.guild.text_channels:
                            if 'log' in channel.name.lower() or 'mod' in channel.name.lower():
                                await channel.send(embed=log_embed)
                                break
                    except:
                        pass
                
                return True
            
            return False
            
        except Exception as e:
            print(f"Error in AI moderation: {str(e)}")
            return False
    
    async def analyze_message_sentiment(self, text):
        if not self.openai_client:
            return {"error": "AI not available"}
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "Analyze sentiment of text. Respond with JSON: {'sentiment': 'positive/negative/neutral', 'score': float 0-1, 'toxicity': float 0-1, 'analysis': string}"},
                    {"role": "user", "content": text}
                ],
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content or "{}")
        except Exception as e:
            return {"error": str(e)}
    
    async def check_user_profile(self, member):
        if not self.openai_client:
            return {"error": "AI not available"}
        try:
            profile_data = f"Username: {member.name}, Created: {member.created_at}, Joined: {member.joined_at if hasattr(member, 'joined_at') else 'N/A'}"
            response = await self.openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "Analyze user profile for suspicious patterns. Respond with JSON: {'suspicious': boolean, 'risk_level': 'low/medium/high', 'reasons': list, 'trust_score': float 0-100}"},
                    {"role": "user", "content": profile_data}
                ],
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content or "{}")
        except Exception as e:
            return {"error": str(e)}
    
    async def check_spam(self, text):
        if not self.openai_client:
            return {"error": "AI not available"}
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "Detect spam/promotional content. Respond with JSON: {'is_spam': boolean, 'confidence': float 0-1, 'spam_type': string, 'reason': string}"},
                    {"role": "user", "content": text}
                ],
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content or "{}")
        except Exception as e:
            return {"error": str(e)}
    
    async def check_link_safety(self, url):
        if not self.openai_client:
            return {"error": "AI not available"}
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "Analyze URL safety. Respond with JSON: {'safe': boolean, 'risk_level': 'low/medium/high', 'concerns': list, 'recommendation': string}"},
                    {"role": "user", "content": f"Analyze this URL: {url}"}
                ],
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content or "{}")
        except Exception as e:
            return {"error": str(e)}
    
    async def analyze_user_history(self, messages):
        if not self.openai_client:
            return {"error": "AI not available"}
        try:
            history_text = "\n".join([f"{i+1}. {msg}" for i, msg in enumerate(messages[:50])])
            response = await self.openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "Analyze message history for patterns. Respond with JSON: {'behavior_score': float 0-100, 'red_flags': list, 'positive_traits': list, 'recommendation': string}"},
                    {"role": "user", "content": f"User message history:\n{history_text}"}
                ],
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content or "{}")
        except Exception as e:
            return {"error": str(e)}
    
    async def detect_raid_pattern(self, recent_joins):
        if not self.openai_client:
            return {"error": "AI not available"}
        try:
            join_data = f"Recent joins: {recent_joins} users in short timespan"
            response = await self.openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "Detect potential raid activity. Respond with JSON: {'is_raid': boolean, 'confidence': float 0-1, 'severity': 'low/medium/high', 'action_needed': string}"},
                    {"role": "user", "content": join_data}
                ],
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content or "{}")
        except Exception as e:
            return {"error": str(e)}
    
    async def analyze_server_health(self, server_data):
        if not self.openai_client:
            return {"error": "AI not available"}
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "Analyze server health metrics. Respond with JSON: {'health_score': float 0-100, 'issues': list, 'recommendations': list, 'positive_aspects': list}"},
                    {"role": "user", "content": server_data}
                ],
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content or "{}")
        except Exception as e:
            return {"error": str(e)}
    
    async def suggest_moderation_action(self, context):
        if not self.openai_client:
            return {"error": "AI not available"}
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "Suggest moderation action. Respond with JSON: {'action': string, 'severity': 'low/medium/high', 'reasoning': string, 'alternatives': list}"},
                    {"role": "user", "content": context}
                ],
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content or "{}")
        except Exception as e:
            return {"error": str(e)}
    
    async def detect_language(self, text):
        if not self.openai_client:
            return {"error": "AI not available"}
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "Detect language and provide info. Respond with JSON: {'language': string, 'confidence': float 0-1, 'contains_profanity': boolean}"},
                    {"role": "user", "content": text}
                ],
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content or "{}")
        except Exception as e:
            return {"error": str(e)}
