import streamlit as st
import google.generativeai as genai
from duckduckgo_search import DDGS
import time

# --- APP CONFIGURATION ---
st.set_page_config(page_title="Daily GK Fetcher", page_icon="📰", layout="wide")

st.title("📰 Daily Current Affairs App")
st.markdown("Sources: **GKToday** & **Drishti IAS**")

# --- SIDEBAR (Settings) ---
with st.sidebar:
    st.header("⚙️ Settings")
    api_key = st.text_input("Enter Google Gemini API Key", type="password")
    st.info("Get your free key from: [aistudio.google.com](https://aistudio.google.com/)")
    
    # Date Picker
    selected_date = st.date_input("Select Date for News", value="today")
    fetch_btn = st.button("Fetch News 🚀", type="primary")

# --- MAIN APP LOGIC ---
if fetch_btn:
    if not api_key:
        st.error("⚠️ Please enter your API Key in the sidebar first!")
    else:
        status_box = st.status("🔍 Searching the web...", expanded=True)
        
        try:
            # 1. SETUP SEARCH
            date_str = selected_date.strftime("%B %d, %Y")
            st.write(f"**Target Date:** {date_str}")
            
            queries = [
                f"site:gktoday.in current affairs {date_str}",
                f"site:drishtiias.com daily news analysis {date_str}",
                f"site:gktoday.in gk quiz {date_str}",
                f"top national international news {date_str} india"
            ]

            # 2. FETCH LINKS & CONTENT
            raw_content = ""
            status_box.write("🌐 Browsing GKToday & Drishti IAS...")
            
            with DDGS() as ddgs:
                for q in queries:
                    results = list(ddgs.text(q, max_results=3))
                    for r in results:
                        raw_content += f"SOURCE: {r['title']}\nTEXT: {r['body']}\nLINK: {r['href']}\n\n"
                    time.sleep(0.5)

            if len(raw_content) < 50:
                status_box.update(label="❌ No data found!", state="error")
                st.error("Could not find news for this specific date. Try a different date.")
            else:
                status_box.write("🧠 AI is processing the report...")
                
                # 3. AI GENERATION
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-pro')
                
                prompt = f"""
                Act as a strict Exam Tutor. 
                Using the raw data below (fetched from GKToday/Drishti for {date_str}), compile a 'Comprehensive Current Affairs Report'.
                
                RAW DATA:
                {raw_content}

                **REQUIREMENTS:**
                1. **COVERAGE:** Do NOT skip any major news. Include Banking, Defence, Awards, Summits, and Science.
                2. **FORMAT:**
                   - **Headline:** (Bold)
                   - **News:** (Clear Summary)
                   - **Static GK:** (Link it to History/Geography/Constitution/HQ).
                3. **ONE-LINERS:** A section for quick facts.
                
                Make it easy to read.
                """
                
                response = model.generate_content(prompt)
                
                status_box.update(label="✅ News Ready!", state="complete")
                
                # 4. DISPLAY RESULT
                st.markdown("---")
                st.markdown(response.text)
                
        except Exception as e:
            st.error(f"An error occurred: {e}")
