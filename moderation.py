import os
import discord
from dotenv import load_dotenv
import google.generativeai as genai
import json

load_dotenv()

class ModerationSystem:
    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.gemini_client = None
        
        if self.gemini_api_key:
            genai.configure(api_key=self.gemini_api_key)
            list_of_models = genai.list_models()
            print(f"Available Gemini models: {[model.name for model in list_of_models]}")
            self.gemini_client = genai.GenerativeModel('gemini-2.0-flash')
            print("✅ AI Moderation system initialized with Gemini")
        else:
            print("⚠️ Gemini API key not found. AI moderation will be disabled.")
    
    async def check_message(self, message, bot):
        if not self.gemini_client:
            return False
        
        if message.author.bot:
            return False
        
        if message.content.startswith('.'):
            return False
        
        try:
            content_to_check = message.content
            if not content_to_check or len(content_to_check.strip()) < 3:
                return False
            
            prompt = f"""You are a content moderation AI. Analyze the following message for inappropriate content including: hate speech, harassment, sexual content, violence, self-harm, spam, or any other harmful content. 

Respond with JSON in this exact format: {{"is_inappropriate": boolean, "severity": "low/medium/high", "reason": "string", "categories": ["list", "of", "strings"]}}. Be strict but fair.

Analyze this message: {content_to_check}"""

            response = await self.gemini_client.generate_content_async(prompt)
            
            # Extract JSON from response text
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith('```'):
                response_text = response_text[3:-3].strip()
            
            result = json.loads(response_text)
            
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
        if not self.gemini_client:
            return {"error": "AI not available"}
        try:
            prompt = f"""Analyze sentiment of text. Respond with JSON: {{"sentiment": "positive/negative/neutral", "score": "float 0-1", "toxicity": "float 0-1", "analysis": "string"}}

Text to analyze: {text}"""
            
            response = await self.gemini_client.generate_content_async(prompt)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith('```'):
                response_text = response_text[3:-3].strip()
            
            return json.loads(response_text)
        except Exception as e:
            return {"error": str(e)}
    
    async def check_user_profile(self, member):
        if not self.gemini_client:
            return {"error": "AI not available"}
        try:
            profile_data = f"Username: {member.name}, Created: {member.created_at}, Joined: {member.joined_at if hasattr(member, 'joined_at') else 'N/A'}"
            prompt = f"""Analyze user profile for suspicious patterns. Respond with JSON: {{"suspicious": "boolean", "risk_level": "low/medium/high", "reasons": ["list"], "trust_score": "float 0-100"}}

Profile data: {profile_data}"""
            
            response = await self.gemini_client.generate_content_async(prompt)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith('```'):
                response_text = response_text[3:-3].strip()
            
            return json.loads(response_text)
        except Exception as e:
            return {"error": str(e)}
    
    async def check_spam(self, text):
        if not self.gemini_client:
            return {"error": "AI not available"}
        try:
            prompt = f"""Detect spam/promotional content. Respond with JSON: {{"is_spam": "boolean", "confidence": "float 0-1", "spam_type": "string", "reason": "string"}}

Text to analyze: {text}"""
            
            response = await self.gemini_client.generate_content_async(prompt)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith('```'):
                response_text = response_text[3:-3].strip()
            
            return json.loads(response_text)
        except Exception as e:
            return {"error": str(e)}
    
    async def check_link_safety(self, url):
        if not self.gemini_client:
            return {"error": "AI not available"}
        try:
            prompt = f"""Analyze URL safety. Respond with JSON: {{"safe": "boolean", "risk_level": "low/medium/high", "concerns": ["list"], "recommendation": "string"}}

Analyze this URL: {url}"""
            
            response = await self.gemini_client.generate_content_async(prompt)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith('```'):
                response_text = response_text[3:-3].strip()
            
            return json.loads(response_text)
        except Exception as e:
            return {"error": str(e)}
    
    async def analyze_user_history(self, messages):
        if not self.gemini_client:
            return {"error": "AI not available"}
        try:
            history_text = "\n".join([f"{i+1}. {msg}" for i, msg in enumerate(messages[:50])])
            prompt = f"""Analyze message history for patterns. Respond with JSON: {{"behavior_score": "float 0-100", "red_flags": ["list"], "positive_traits": ["list"], "recommendation": "string"}}

User message history:
{history_text}"""
            
            response = await self.gemini_client.generate_content_async(prompt)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith('```'):
                response_text = response_text[3:-3].strip()
            
            return json.loads(response_text)
        except Exception as e:
            return {"error": str(e)}
    
    async def detect_raid_pattern(self, recent_joins):
        if not self.gemini_client:
            return {"error": "AI not available"}
        try:
            join_data = f"Recent joins: {recent_joins} users in short timespan"
            prompt = f"""Detect potential raid activity. Respond with JSON: {{"is_raid": "boolean", "confidence": "float 0-1", "severity": "low/medium/high", "action_needed": "string"}}

{join_data}"""
            
            response = await self.gemini_client.generate_content_async(prompt)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith('```'):
                response_text = response_text[3:-3].strip()
            
            return json.loads(response_text)
        except Exception as e:
            return {"error": str(e)}
    
    async def analyze_server_health(self, server_data):
        if not self.gemini_client:
            return {"error": "AI not available"}
        try:
            prompt = f"""Analyze server health metrics. Respond with JSON: {{"health_score": "float 0-100", "issues": ["list"], "recommendations": ["list"], "positive_aspects": ["list"]}}

Server data: {server_data}"""
            
            response = await self.gemini_client.generate_content_async(prompt)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith('```'):
                response_text = response_text[3:-3].strip()
            
            return json.loads(response_text)
        except Exception as e:
            return {"error": str(e)}
    
    async def suggest_moderation_action(self, context):
        if not self.gemini_client:
            return {"error": "AI not available"}
        try:
            prompt = f"""Suggest moderation action. Respond with JSON: {{"action": "string", "severity": "low/medium/high", "reasoning": "string", "alternatives": ["list"]}}

Context: {context}"""
            
            response = await self.gemini_client.generate_content_async(prompt)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith('```'):
                response_text = response_text[3:-3].strip()
            
            return json.loads(response_text)
        except Exception as e:
            return {"error": str(e)}
    
    async def detect_language(self, text):
        if not self.gemini_client:
            return {"error": "AI not available"}
        try:
            prompt = f"""Detect language and provide info. Respond with JSON: {{"language": "string", "confidence": "float 0-1", "contains_profanity": "boolean"}}

Text to analyze: {text}"""
            
            response = await self.gemini_client.generate_content_async(prompt)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:-3].strip()
            elif response_text.startswith('```'):
                response_text = response_text[3:-3].strip()
            
            return json.loads(response_text)
        except Exception as e:
            return {"error": str(e)}
