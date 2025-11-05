import streamlit as st
import time
from datetime import datetime
import os

# Try to import agents, but don't break if they fail
agent = None
voice = None

try:
    from agents.marketing_graph import MarketingPlannerAgent
    agent = MarketingPlannerAgent()
except Exception as e:
    pass

try:
    from tools.voice_assistant import VoiceAssistant
    voice = VoiceAssistant()
except Exception as e:
    pass

# ============================================
# GROQ AI INTEGRATION
# ============================================
def get_groq_client():
    """Initialize Groq client"""
    try:
        from groq import Groq
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            return None
        return Groq(api_key=api_key)
    except Exception as e:
        return None

def translate_with_groq(text, target_language="Swahili", source_language="English"):
    """Translate using Groq AI"""
    client = get_groq_client()
    if not client:
        return text
    
    try:
        prompt = f"""Translate the following text from {source_language} to {target_language}. 
Return ONLY the translation, nothing else.

Text: {text}"""
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1000
        )
        
        return response.choices[0].message.content.strip()
    except Exception:
        return text

def get_smart_business_advice(user_question, language="English", conversation_history=[]):
    """Get intelligent business advice using Groq AI"""
    client = get_groq_client()
    if not client:
        return "I'm having trouble connecting. Please check your GROQ_API_KEY."
    
    try:
        system_prompt = f"""You are BizElevate, an expert marketing and business advisor specializing in the Kenyan market. 

Your role:
- Give practical, actionable business advice
- Focus on Kenyan market context (Kenya shillings, local platforms, cultural nuances)
- Be conversational and supportive
- Provide specific strategies, not generic advice
- Include budget estimates in KES
- Recommend local tools and platforms (M-Pesa, WhatsApp Business, etc.)

Respond in {language} language naturally and conversationally.
Keep responses concise (3-5 sentences) but valuable.
Be encouraging and practical."""

        messages = [{"role": "system", "content": system_prompt}]
        
        for msg in conversation_history[-6:]:
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        messages.append({"role": "user", "content": user_question})
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.7,
            max_tokens=800
        )
        
        return response.choices[0].message.content.strip()
    
    except Exception as e:
        return f"Error: {str(e)}"

def generate_voice_summary_smart(business_data, language="English"):
    """Generate intelligent voice summary of business advice"""
    client = get_groq_client()
    if not client:
        return None
    
    try:
        prompt = f"""Based on this business information, create a concise, encouraging 2-3 minute marketing advice summary in {language}:

Business: {business_data.get('business_name', 'the business')}
Products: {business_data.get('products', 'various products/services')}
Target Customers: {business_data.get('target_customers', 'local customers')}
Budget: KES {business_data.get('budget', '20,000')}/month
Goals: {business_data.get('goals', 'growth')}

Create a summary that:
1. Acknowledges their business briefly (1 sentence)
2. Gives 3-4 KEY actionable marketing strategies specific to their situation
3. Explains WHY each strategy works in Kenya
4. Provides realistic timeline expectations
5. Ends with encouragement

Be conversational, practical, and specific to Kenya. 
DO NOT just read back their inputs.
Focus on YOUR ADVICE and STRATEGIES that will help them succeed."""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8,
            max_tokens=1200
        )
        
        return response.choices[0].message.content.strip()
    
    except Exception:
        return None

# ============================================
# AUDIO RECORDING & TRANSCRIPTION
# ============================================
def record_audio_streamlit():
    """Record audio using streamlit-audiorec"""
    try:
        from st_audiorec import st_audiorec
        
        audio_bytes = st_audiorec()
        
        if audio_bytes:
            # Save to temporary file
            audio_path = f"temp_recording_{int(time.time())}.wav"
            with open(audio_path, "wb") as f:
                f.write(audio_bytes)
            return audio_path, audio_bytes
        return None, None
    except ImportError:
        st.error("⚠️ Install: pip install streamlit-audiorec")
        return None, None
    except Exception as e:
        st.error(f"Recording error: {e}")
        return None, None

def transcribe_audio_groq(audio_path, language_code="en"):
    """Transcribe audio using Groq Whisper"""
    try:
        from groq import Groq
        
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            return None
        
        client = Groq(api_key=api_key)
        
        with open(audio_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                file=audio_file,
                model="whisper-large-v3-turbo",
                language=language_code,
                response_format="text"
            )
        
        return transcription
    except Exception as e:
        st.error(f"Transcription error: {str(e)}")
        return None

# ============================================
# ELEVENLABS VOICE GENERATION
# ============================================
def generate_voice_elevenlabs(text, voice_name="Rachel"):
    """Generate voice using ElevenLabs"""
    try:
        # Try new import method first
        try:
            from elevenlabs import ElevenLabs, save
            client_method = "new"
        except ImportError:
            # Fallback to old import method
            from elevenlabs import generate, save, set_api_key
            client_method = "old"
        
        api_key = os.getenv("ELEVENLABS_API_KEY")
        if not api_key:
            return None, "Set ELEVENLABS_API_KEY environment variable"
        
        voice_mapping = {
            "rachel": "21m00Tcm4TlvDq8ikWAM",
            "bella": "EXAVITQu4vr4xnSDxMaL", 
            "adam": "pNInz6obpgDQGcFmaJgB",
            "antoni": "ErXwobaYiN019PkySvjV",
            "elli": "MF3mGyEYCl7XYWbV9V6O"
        }
        
        voice_id = voice_mapping.get(voice_name.lower(), "21m00Tcm4TlvDq8ikWAM")
        
        # Generate audio based on client method
        if client_method == "new":
            client = ElevenLabs(api_key=api_key)
            audio = client.generate(
                text=text,
                voice=voice_id,
                model="eleven_multilingual_v2"
            )
        else:
            # Old method
            set_api_key(api_key)
            audio = generate(
                text=text,
                voice=voice_id,
                model="eleven_multilingual_v2"
            )
        
        audio_path = f"temp_audio_{int(time.time())}.mp3"
        
        # Save audio
        if hasattr(audio, '__iter__') and not isinstance(audio, (str, bytes)):
            # If audio is a generator/iterator, collect bytes
            audio_bytes = b''.join(audio)
            with open(audio_path, "wb") as f:
                f.write(audio_bytes)
        else:
            # If audio is already bytes
            save(audio, audio_path)
        
        return audio_path, None
        
    except Exception as e:
        return None, f"Error: {str(e)}"

# ============================================
# KENYAN LANGUAGES
# ============================================
KENYAN_LANGUAGES = {
    "English": {"code": "en", "greeting": "Hello! I'm your marketing advisor. How can I help grow your business?"},
    "Swahili": {"code": "sw", "greeting": "Habari! Mimi ni mshauri wako wa biashara. Naweza kukusaidiaje?"},
    "Kikuyu": {"code": "ki", "greeting": "Wĩ mwega! Ndakwendia atĩa gũkũra biashara yaku?"},
    "Luhya": {"code": "luy", "greeting": "Mrembe! Nindakhukonesia atia okukhula biashara yekho?"},
    "Luo": {"code": "luo", "greeting": "Oyawore! Dakony nade mondo ohalani odonj maber?"},
    "Kamba": {"code": "kam", "greeting": "Mwĩkalo! Ndakwendya atĩa kũkũa biashara yaku?"}
}

# ============================================
# DETAILED PLAN GENERATOR
# ============================================
def generate_detailed_plan(data):
    """Generate a comprehensive marketing plan"""
    business = data['business_name']
    products = data['products']
    customers = data['target_customers']
    goals_list = data['goals'].split(", ")
    budget = data['budget']
    channels_list = data['channels'].split(", ")
    
    return f"""# 🚀 Comprehensive Marketing Plan for {business}

## 📋 Executive Summary

**Business Overview:**
{business} specializes in {products}. This comprehensive 90-day marketing strategy is designed to target {customers} with a monthly budget of KES {budget:,}.

**Strategic Focus:**
This plan leverages {len(channels_list)} primary marketing channels to achieve {len(goals_list)} key business objectives, creating a cohesive multi-channel approach that maximizes ROI and market penetration.

---

## 🎯 Target Audience Analysis

### Customer Profile
**Primary Target:** {customers}

**Demographics:**
- Age Range: 25-45 years
- Location: Urban centers (Nairobi, Mombasa, Kisumu, Nakuru)
- Income Level: Middle to upper-middle class
- Digital Literacy: High - active on social media and mobile platforms

**Psychographics:**
- Value quality and authenticity in products/services
- Seek convenience and time-saving solutions
- Influenced by social proof and peer recommendations
- Price-conscious but willing to pay for value
- Mobile-first consumers who research before purchasing

**Behavioral Patterns:**
- Peak online activity: 7-9 AM, 12-2 PM, 7-10 PM
- Prefer visual content (images, videos, infographics)
- Engage with brands that tell authentic stories
- Respond well to limited-time offers and exclusivity
- Trust user-generated content and testimonials

**Pain Points:**
- Finding reliable, quality products/services
- Time constraints in busy schedules
- Concern about value for money
- Need for trustworthy brands
- Desire for convenient purchasing options

---

## 🎯 Marketing Goals & Objectives

{chr(10).join(f"### {i+1}. {goal}" + f'''
**Target Metrics:**
- Increase by 30-50% within 90 days
- Track weekly progress
- Adjust strategy based on performance data
''' for i, goal in enumerate(goals_list))}

---

## 📱 Channel Strategy & Content Plan

{chr(10).join(f"### {channel}" + f'''

**Strategy:**
- Post frequency: 4-6 times per week
- Optimal posting times: Morning (8-10 AM) and Evening (7-9 PM)
- Content mix: 40% Educational, 30% Promotional, 20% Engagement, 10% User-generated

**Content Ideas:**
1. Behind-the-scenes stories showing your business process
2. Customer testimonials and success stories
3. Product demonstrations and how-to guides
4. Interactive polls and Q&A sessions
5. Limited-time offers and flash sales
6. Educational tips related to your industry
7. User-generated content campaigns
8. Live sessions and webinars

**Engagement Tactics:**
- Respond to comments within 1 hour
- Create interactive Stories/Reels
- Use relevant hashtags (#KenyanBusiness #NairobiMarket)
- Collaborate with micro-influencers
- Run contests and giveaways monthly
''' for channel in channels_list)}

---

## 💰 Budget Allocation (KES {budget:,}/month)

### Investment Breakdown:

**1. Paid Advertising (40%) - KES {int(budget * 0.4):,}**
- Facebook/Instagram Ads: KES {int(budget * 0.25):,}
- Google Ads (Search/Display): KES {int(budget * 0.10):,}
- WhatsApp Business promotions: KES {int(budget * 0.05):,}

**2. Content Creation (30%) - KES {int(budget * 0.3):,}**
- Professional photography/videography: KES {int(budget * 0.15):,}
- Graphic design and templates: KES {int(budget * 0.08):,}
- Copywriting and content planning: KES {int(budget * 0.07):,}

**3. Tools & Technology (15%) - KES {int(budget * 0.15):,}**
- Social media management tools: KES {int(budget * 0.05):,}
- Analytics and reporting software: KES {int(budget * 0.05):,}
- Email marketing platform: KES {int(budget * 0.05):,}

**4. Community Building (10%) - KES {int(budget * 0.10):,}**
- Influencer collaborations: KES {int(budget * 0.07):,}
- Customer rewards program: KES {int(budget * 0.03):,}

**5. Contingency Fund (5%) - KES {int(budget * 0.05):,}**
- Emergency campaigns
- Opportunity investments
- A/B testing budget

---

## 🗓️ 90-Day Implementation Roadmap

### 📅 MONTH 1: Foundation & Launch (Days 1-30)

**Week 1-2: Setup & Preparation**
✅ Audit all existing marketing channels
✅ Set up analytics tracking (Google Analytics, Meta Pixel)
✅ Create brand guidelines and content templates
✅ Develop content calendar for first month
✅ Prepare 20+ pieces of content in advance
✅ Set up customer relationship management system

**Week 3-4: Soft Launch**
🚀 Begin consistent posting across all channels
🚀 Launch first paid advertising campaigns (small budget tests)
🚀 Engage actively with audience (respond to all comments)
🚀 Monitor initial performance metrics daily
🚀 A/B test different content types and posting times

**Key Metrics to Track:**
- Follower growth rate (target: +200 followers)
- Engagement rate (target: 3-5%)
- Website traffic (target: 500+ visitors)
- Cost per click (monitor and optimize)
- Reach and impressions

---

### 📅 MONTH 2: Optimization & Growth (Days 31-60)

**Week 5-6: Analyze & Optimize**
📊 Review Month 1 performance data thoroughly
📊 Identify top-performing content and channels
📊 Pause or adjust underperforming campaigns
📊 Double down budget on successful strategies
📊 Refine target audience based on engagement data

**Week 7-8: Scale Winning Strategies**
📈 Increase budget for top-performing channels by 50%
📈 Launch influencer collaboration campaign
📈 Create user-generated content campaign with incentives
📈 Host first major engagement event (contest/giveaway)
📈 Build email list with lead magnets (free guides, discounts)
📈 Implement retargeting campaigns for website visitors

**Key Metrics to Track:**
- Lead generation (target: 100+ qualified leads)
- Conversion rate (target: 2-3%)
- Customer acquisition cost (optimize to <KES 500)
- Return on ad spend (target: 200%+)
- Email list growth (target: 200+ subscribers)

---

### 📅 MONTH 3: Maximize & Sustain (Days 61-90)

**Week 9-10: Advanced Campaigns**
🎯 Launch retargeting campaigns for warm audiences
🎯 Implement email automation sequences (welcome, nurture, sales)
🎯 Create video marketing content series
🎯 Develop strategic partnerships with complementary businesses
🎯 Launch customer referral program with incentives
🎯 Host live Q&A or product demonstration event

**Week 11-12: Review & Plan Ahead**
📋 Comprehensive 90-day performance review
📋 Calculate overall ROI and compare against goals
📋 Document top 3 successes and key learnings
📋 Survey customers for feedback and testimonials
📋 Create next quarter strategy based on insights
📋 Celebrate wins with team and loyal customers!

**Key Metrics to Track:**
- Overall ROI (target: 300%+)
- Customer lifetime value
- Brand awareness metrics (surveys, mentions)
- Customer satisfaction scores (NPS)
- Repeat purchase rate

---

## 📊 Success Metrics & KPIs

### Short-Term (30 Days):
✓ 500+ new followers across all platforms
✓ 5% average engagement rate
✓ 1,000+ website visits
✓ 50+ qualified leads
✓ 10+ conversions/sales

### Mid-Term (60 Days):
✓ 1,500+ new followers
✓ 7% average engagement rate
✓ 3,000+ website visits
✓ 150+ qualified leads
✓ 35+ conversions/sales

### Long-Term (90 Days):
✓ 3,000+ new followers
✓ 10% average engagement rate
✓ 6,000+ website visits
✓ 300+ qualified leads
✓ 75+ conversions/sales
✓ 200%+ ROI on marketing spend

---

## 🎨 Content Calendar Template

### Weekly Structure:

**Monday:** Motivational/Inspirational post
**Tuesday:** Educational content (tips, how-tos)
**Wednesday:** Product spotlight/demonstration
**Thursday:** Behind-the-scenes content
**Friday:** Customer testimonial/success story
**Saturday:** Engagement post (poll, question, contest)
**Sunday:** Community-focused content

### Content Types to Rotate:
- 📸 Static images with compelling captions
- 🎥 Short-form videos (Reels, TikToks, Stories)
- 📊 Infographics and data visualizations
- 📝 Blog posts and articles
- 🎙️ Podcasts or audio content
- 📺 Live videos and webinars
- 🎁 Contests and giveaways
- 💬 User-generated content features

---

## 🚨 Risk Mitigation & Contingencies

**Potential Challenges:**

1. **Low Initial Engagement**
   - Solution: Invest more in community building and influencer partnerships
   - Increase frequency of interactive content
   
2. **High Cost Per Acquisition**
   - Solution: Refine targeting parameters
   - Test different ad creatives and copy
   - Focus on organic growth strategies

3. **Platform Algorithm Changes**
   - Solution: Diversify across multiple channels
   - Build owned audience (email list)
   - Focus on engagement quality over quantity

4. **Competitive Pressure**
   - Solution: Emphasize unique value proposition
   - Focus on customer service excellence
   - Create loyal community through consistent value

---

## 🎯 Next Steps - Action Items

**Immediate Actions (This Week):**
1. ✅ Review and approve this marketing plan
2. ✅ Set up all necessary accounts and tools
3. ✅ Create initial content batch
4. ✅ Schedule first week of posts
5. ✅ Launch first ad campaigns

**This Month:**
- Establish consistent posting rhythm
- Monitor and respond to all engagement
- Track metrics weekly
- Adjust strategy based on data

**Ongoing:**
- Weekly content creation sessions
- Daily engagement (15-30 minutes)
- Weekly metrics review
- Monthly strategy optimization

---

## 📞 Support & Resources

**Tools Recommended:**
- Social Media Management: Buffer, Hootsuite, or Meta Business Suite
- Design: Canva Pro
- Analytics: Google Analytics, Meta Business Suite
- Email Marketing: Mailchimp or SendinBlue
- Customer Management: WhatsApp Business

**Learning Resources:**
- Facebook Blueprint (free courses)
- Google Digital Garage
- HubSpot Academy
- Local marketing communities and networks

---

## ✨ Conclusion

This comprehensive 90-day marketing plan provides {business} with a clear roadmap to achieve {goals_list[0]} through strategic use of {channels_list[0]} and {channels_list[1] if len(channels_list) > 1 else 'other channels'}. 

**Key Success Factors:**
1. Consistent execution of the plan
2. Data-driven decision making
3. Rapid testing and iteration
4. Customer-centric approach
5. Authentic brand storytelling

**Remember:** Marketing success is a marathon, not a sprint. Stay consistent, track your metrics, and don't be afraid to pivot when data shows a better path forward.

---

*Plan Generated: {datetime.now().strftime('%B %d, %Y at %H:%M')}*
*Powered by BizElevate AI Marketing Intelligence*
*🇰🇪 Optimized for the Kenyan Market*
"""

# ============================================
# PAGE CONFIG
# ============================================
st.set_page_config(
    page_title="BizElevate | AI Marketing Intelligence",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# SESSION STATE
# ============================================
if 'marketing_plan' not in st.session_state:
    st.session_state.marketing_plan = None
if 'audio_generated' not in st.session_state:
    st.session_state.audio_generated = False
if 'audio_file' not in st.session_state:
    st.session_state.audio_file = None
if 'business_name' not in st.session_state:
    st.session_state.business_name = None
if 'business_data' not in st.session_state:
    st.session_state.business_data = {}
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'show_chat' not in st.session_state:
    st.session_state.show_chat = False

# ============================================
# CUSTOM CSS
# ============================================
st.markdown("""
<style>
    .stApp {
        background: #050510;
    }
    
    .brand-logo {
        font-size: 5rem;
        font-weight: 900;
        background: linear-gradient(135deg, #818cf8, #c084fc, #f472b6, #fb923c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
    }
    
    .brand-tagline {
        font-size: 1.3rem;
        color: #94a3b8;
        text-align: center;
        text-transform: uppercase;
        letter-spacing: 3px;
    }
    
    .sub-header {
        text-align: center;
        color: #64748b;
        margin: 1rem 0 3rem 0;
    }
    
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #6366f1, #8b5cf6, #d946ef);
        color: white;
        font-weight: 700;
        border: none;
        padding: 1rem;
        border-radius: 16px;
        text-transform: uppercase;
    }
    
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    .user-message {
        background: #1e293b;
        margin-left: 20%;
    }
    
    .bot-message {
        background: #312e81;
        margin-right: 20%;
    }
    
    h1, h2, h3 { color: #f1f5f9 !important; }
    p, li, div { color: #cbd5e1 !important; }
    
    [data-testid="stMetricValue"] {
        background: linear-gradient(135deg, #818cf8, #c084fc, #f472b6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2rem !important;
        font-weight: 900 !important;
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# HEADER
# ============================================
st.markdown('<div class="brand-logo">BizElevate</div>', unsafe_allow_html=True)
st.markdown('<div class="brand-tagline">AI Marketing Intelligence</div>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Powered by LangGraph, Groq AI & ElevenLabs</p>', unsafe_allow_html=True)

# ============================================
# CHAT TOGGLE
# ============================================
col_chat1, col_chat2 = st.columns([3, 1])
with col_chat2:
    if st.button("💬 Chat Assistant" if not st.session_state.show_chat else "📊 Marketing Plan"):
        st.session_state.show_chat = not st.session_state.show_chat
        st.rerun()

# ============================================
# CHAT INTERFACE
# ============================================
if st.session_state.show_chat:
    st.markdown("## 💬 AI Marketing Assistant")
    st.markdown("Ask me anything about growing your business in Kenya!")
    
    # Language selector
    col1, col2 = st.columns([2, 1])
    with col1:
        selected_language = st.selectbox(
            "🌍 Select Language / Chagua Lugha",
            list(KENYAN_LANGUAGES.keys()),
            index=0
        )
    
    with col2:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()
    
    language_info = KENYAN_LANGUAGES[selected_language]
    language_code = language_info["code"]
    
    # Welcome
    if not st.session_state.chat_history:
        st.info(f"🤖 {language_info['greeting']}")
    
    # Chat history
    st.markdown("### 💬 Conversation")
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.chat_history:
            if msg['role'] == 'user':
                st.markdown(f'<div class="chat-message user-message">👤 You: {msg["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="chat-message bot-message">🤖 BizElevate: {msg["content"]}</div>', unsafe_allow_html=True)
    
    # Input
    st.markdown("---")
    input_method = st.radio("Input method", ["💬 Text", "🎤 Voice"], horizontal=True)
    
    if input_method == "💬 Text":
        user_input = st.text_input("Your question:", placeholder=f"Ask in {selected_language}...")
        
        if st.button("📤 Send") and user_input:
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            
            with st.spinner("Thinking..."):
                if selected_language != "English":
                    question_en = translate_with_groq(user_input, "English", selected_language)
                else:
                    question_en = user_input
                
                advice_en = get_smart_business_advice(question_en, "English", st.session_state.chat_history)
                
                if selected_language != "English":
                    advice = translate_with_groq(advice_en, selected_language, "English")
                else:
                    advice = advice_en
                
                st.session_state.chat_history.append({"role": "assistant", "content": advice})
            
            st.rerun()
    
    else:  # Voice
        st.markdown("🎤 **Record your question:**")
        
        # Record audio - this returns tuple (path, bytes) or (None, None)
        audio_result = record_audio_streamlit()
        
        # Check if we got audio data
        if audio_result and audio_result[0]:
            audio_path = audio_result[0]
            
            col_v1, col_v2 = st.columns([3, 1])
            with col_v1:
                st.success("✅ Audio recorded! Click 'Process' to submit →")
            with col_v2:
                if st.button("🎯 Process", key="process_voice", use_container_width=True):
                    with st.spinner("👂 Listening..."):
                        text = transcribe_audio_groq(audio_path, language_code)
                        
                        if text:
                            st.success(f"✅ Heard: *{text}*")
                            st.session_state.chat_history.append({"role": "user", "content": text})
                            
                            # Translate if needed
                            if selected_language != "English":
                                question_en = translate_with_groq(text, "English", selected_language)
                            else:
                                question_en = text
                            
                            # Get advice
                            advice_en = get_smart_business_advice(question_en, "English", st.session_state.chat_history)
                            
                            # Translate response if needed
                            if selected_language != "English":
                                advice = translate_with_groq(advice_en, selected_language, "English")
                            else:
                                advice = advice_en
                            
                            st.session_state.chat_history.append({"role": "assistant", "content": advice})
                            
                            # Cleanup
                            try:
                                if os.path.exists(audio_path):
                                    os.remove(audio_path)
                            except:
                                pass
                            
                            st.rerun()
                        else:
                            st.error("❌ Could not understand audio. Please try again.")
        else:
            st.info("👆 Click the microphone icon above to start recording")

# ============================================
# MAIN MARKETING PLAN INTERFACE
# ============================================
else:
    # ============================================
    # SIDEBAR
    # ============================================
    with st.sidebar:
        st.markdown("## 🎯 Business Details")
        
        business_name = st.text_input("Business Name", placeholder="Enter your business name...")
        products = st.text_area("Products or Services", placeholder="What you offer...", height=120)
        target_customers = st.text_area("Target Customers", placeholder="Your ideal customers...", height=120)
        
        goals = st.multiselect("Marketing Goals", [
            "🎯 Increase Brand Awareness",
            "💰 Generate More Leads",
            "📈 Boost Sales Revenue",
            "💎 Retain Customers",
            "🚀 Launch New Product",
            "🌍 Expand Markets",
            "👥 Build Community",
            "⭐ Improve Reputation"
        ])
        
        budget = st.number_input("Monthly Budget (KES)", min_value=0, step=5000, value=20000)
        
        channels = st.multiselect("Preferred Channels", [
            "📘 Facebook",
            "📸 Instagram",
            "🐦 Twitter/X",
            "🎵 TikTok",
            "💬 WhatsApp Business",
            "📧 Email Marketing",
            "📱 SMS Marketing",
            "🔍 Google Ads",
            "🎉 Events"
        ])
        
        st.markdown("---")
        enable_voice = st.checkbox("Enable AI Voice Summary", value=True)
        
        if enable_voice:
            voice_choice = st.selectbox("Voice Narrator", ["Rachel", "Bella", "Adam", "Antoni", "Elli"])
            summary_language = st.selectbox("Summary Language", list(KENYAN_LANGUAGES.keys()))
        
        generate_btn = st.button("🚀 Generate Marketing Plan", type="primary")

    # ============================================
    # MAIN CONTENT
    # ============================================

    # Welcome screen
    if not generate_btn and st.session_state.marketing_plan is None:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("### 🤖 AI-Powered")
            st.write("Advanced LangGraph multi-agent system")
        
        with col2:
            st.markdown("### ⚡ Lightning Fast")
            st.write("Powered by Groq AI infrastructure")
        
        with col3:
            st.markdown("### 🎤 Voice-Enabled")
            st.write("ElevenLabs AI voice narration + Chat")
        
        st.markdown("---")
        st.info("👈 Fill out the sidebar form to generate your plan OR click 'Chat Assistant' for instant advice!")

    # Generate plan
    elif generate_btn:
        if not business_name or not products or not target_customers:
            st.error("⚠️ Please fill in all required fields")
            st.stop()
        
        if not goals or not channels:
            st.warning("⚠️ Please select at least one goal and channel")
            st.stop()
        
        # Show agent status
        if not agent:
            st.info("📝 Using enhanced template generator")
        else:
            st.success("✅ Agent loaded successfully!")
        
        progress_bar = st.progress(0)
        status = st.empty()
        
        status.text("📊 Analyzing...")
        progress_bar.progress(25)
        time.sleep(0.5)
        
        status.text("🎯 Creating strategy...")
        progress_bar.progress(50)
        time.sleep(0.5)
        
        status.text("💰 Optimizing budget...")
        progress_bar.progress(75)
        time.sleep(0.5)
        
        try:
            plan_input = {
                "business_name": business_name,
                "products": products,
                "target_customers": target_customers,
                "goals": ", ".join(goals),
                "budget": budget,
                "channels": ", ".join(channels)
            }
            
            # Try to use real agent
            if agent:
                try:
                    if hasattr(agent, 'run'):
                        result = agent.run(plan_input)
                    elif hasattr(agent, 'create_marketing_plan'):
                        result = agent.create_marketing_plan(plan_input)
                    elif hasattr(agent, 'generate_plan'):
                        result = agent.generate_plan(plan_input)
                    else:
                        raise Exception("No valid method found")
                    
                    if not result or len(str(result)) < 500:
                        st.warning("Agent returned incomplete plan. Generating detailed version...")
                        result = generate_detailed_plan(plan_input)
                    
                    st.session_state.marketing_plan = result
                except Exception as e:
                    st.info(f"Using enhanced template (Agent: {e})")
                    st.session_state.marketing_plan = generate_detailed_plan(plan_input)
            else:
                st.session_state.marketing_plan = generate_detailed_plan(plan_input)
            
            st.session_state.business_name = business_name
            st.session_state.business_data = plan_input
            st.session_state.audio_generated = False
            
            status.text("✅ Done!")
            progress_bar.progress(100)
            time.sleep(0.5)
            
            progress_bar.empty()
            status.empty()
            
            st.success("🎉 Your plan is ready!")
            st.balloons()
            st.rerun()
            
        except Exception as e:
            st.error(f"Error: {str(e)}")
            st.stop()

    # Display plan
    if st.session_state.marketing_plan:
        plan = st.session_state.marketing_plan
        
        st.markdown("---")
        st.markdown(f"## 🎯 Marketing Plan for {st.session_state.business_name}")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Budget", f"KES {budget:,}")
        with col2:
            st.metric("Channels", len(channels))
        with col3:
            st.metric("Goals", len(goals))
        with col4:
            st.metric("Duration", "90 Days")
        
        st.markdown("---")
        
        tab1, tab2, tab3 = st.tabs(["📊 Plan", "🎤 Voice Summary", "📥 Download"])
        
        with tab1:
            st.markdown(plan)
        
        with tab2:
            if enable_voice:
                st.markdown("### 🎙️ AI-Generated Voice Summary")
                st.info("This summary provides actionable marketing advice specific to your business, not just a reading of your inputs.")
                
                if not st.session_state.audio_generated:
                    if st.button("🎙️ Generate Voice Summary"):
                        with st.spinner("Creating intelligent summary..."):
                            # Generate smart AI summary
                            summary = generate_voice_summary_smart(
                                st.session_state.business_data,
                                summary_language
                            )
                            
                            if summary:
                                st.success("✅ Summary generated!")
                                
                                # Show the summary text
                                with st.expander("📝 View Summary Text"):
                                    st.markdown(summary)
                                
                                # Generate voice
                                with st.spinner("Generating voice..."):
                                    audio_path, error = generate_voice_elevenlabs(summary, voice_choice)
                                    
                                    if audio_path:
                                        st.session_state.audio_file = audio_path
                                        st.session_state.audio_generated = True
                                        st.success("🎧 Voice ready!")
                                        st.rerun()
                                    else:
                                        st.warning(f"Voice generation issue: {error}")
                                        st.info("💡 Make sure ELEVENLABS_API_KEY is set correctly")
                                        # Show text summary anyway
                                        st.markdown("**Summary (Text):**")
                                        st.markdown(summary)
                            else:
                                st.error("Could not generate summary. Please check GROQ_API_KEY.")
                
                if st.session_state.audio_generated and st.session_state.audio_file:
                    st.success("🎧 Listen to your personalized marketing advice:")
                    st.audio(st.session_state.audio_file)
                    
                    if st.button("🔄 Regenerate Voice"):
                        st.session_state.audio_generated = False
                        if os.path.exists(st.session_state.audio_file):
                            os.remove(st.session_state.audio_file)
                        st.rerun()
            else:
                st.info("Enable 'AI Voice Summary' in the sidebar to hear personalized marketing advice for your business.")
        
        with tab3:
            st.markdown("### 📥 Download Your Marketing Plan")
            
            col_dl1, col_dl2 = st.columns(2)
            
            with col_dl1:
                st.download_button(
                    "📄 Download Plan (Text)",
                    data=plan,
                    file_name=f"{st.session_state.business_name.replace(' ', '_')}_marketing_plan.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            
            with col_dl2:
                if st.session_state.audio_generated and st.session_state.audio_file:
                    with open(st.session_state.audio_file, "rb") as audio_file:
                        st.download_button(
                            "🎵 Download Audio Summary",
                            data=audio_file,
                            file_name=f"{st.session_state.business_name.replace(' ', '_')}_summary.mp3",
                            mime="audio/mpeg",
                            use_container_width=True
                        )
            
            st.success("💾 Save these files for reference and implementation!")
        
        st.markdown("---")
        if st.button("🔄 Create New Plan"):
            st.session_state.marketing_plan = None
            st.session_state.audio_generated = False
            st.session_state.audio_file = None
            st.session_state.business_name = None
            st.session_state.business_data = {}
            st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 2rem;">
    <h3 style="color: #818cf8;">✨ SINGULARITY SQUAD ✨</h3>
    <p style="color: #94a3b8;">Millicent Morara • Victoria Wanjiku • Michell Muhonja • Christine Gatwiri • Christabel Young</p>
    <p style="color: #64748b; font-size: 0.9rem;">Powered by LangGraph • Groq AI • ElevenLabs</p>
    <p style="color: #475569; font-size: 0.85rem;">© 2025 • Made in Kenya 🇰🇪</p>
</div>
""", unsafe_allow_html=True)