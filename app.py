from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import google.generativeai as genai
import os
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Configure Gemini API
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    # Use gemini-1.5-flash for faster responses
    model = genai.GenerativeModel(
        model_name='gemini-2.5-flash',
        generation_config={
            'temperature': 0.7,
            'top_p': 0.95,
            'max_output_tokens': 512,  # Reduced for faster, concise responses
            'candidate_count': 1
        }
    )
    print(f"✅ Gemini API configured (Fast Mode)")
else:
    model = None
    print("⚠️ WARNING: GEMINI_API_KEY not set.")

# Complete 25 Profitability Cases (same as before)
CASE_DATABASE = {
    "Profitability": [
        {
            "id": 1,
            "title": "Beer Manufacturer",
            "sector": "Food & Beverage",
            "difficulty": "Easy",
            "problem_statement": "Your client is a beer manufacturing company that operates in India. The cost structure for the company is poor compared to the international benchmarks. Find out why.",
            "key_context": "3 plants with 30K bottles capacity each at 100% utilization. Competitors produce 50-80K bottles per plant using Chinese machines. Government import restrictions preventing upgrade."
        },
        {
            "id": 2,
            "title": "Diagnostic Center",
            "sector": "Healthcare",
            "difficulty": "Easy",
            "problem_statement": "A diagnostic chain in Mumbai with 4 centers has seen a decrease in profitability. Figure out why.",
            "key_context": "South Mumbai Colaba center (45% revenue) affected. Pathology walk-in patients down 35-40%. New competitor opened with aggressive 30-40% referral commissions."
        },
        {
            "id": 3,
            "title": "Education Provider",
            "sector": "Education",
            "difficulty": "Easy",
            "problem_statement": "An education provider is experiencing declining profitability. Identify the root cause.",
            "key_context": "Online education platform facing competition and pricing pressure."
        },
        {
            "id": 4,
            "title": "Urban Company",
            "sector": "Consumer Tech",
            "difficulty": "Easy-Moderate",
            "problem_statement": "Urban Company, a home services platform, is facing profitability challenges. Help them diagnose the issue.",
            "key_context": "Service marketplace with supply and demand dynamics. Worker retention and quality issues."
        },
        {
            "id": 5,
            "title": "Home Loan Provider",
            "sector": "Financial Services",
            "difficulty": "Moderate",
            "problem_statement": "A home loan provider has seen declining profits. What's causing this?",
            "key_context": "NBFC facing NPA issues and rising cost of funds."
        },
        {
            "id": 6,
            "title": "Port Operator",
            "sector": "Logistics",
            "difficulty": "Moderate",
            "problem_statement": "A port operator is experiencing declining profitability. Find the root cause.",
            "key_context": "Container throughput and turnaround time issues affecting revenue."
        },
        {
            "id": 7,
            "title": "Water Purifier Manufacturer",
            "sector": "Manufacturing",
            "difficulty": "Moderate",
            "problem_statement": "A water purifier manufacturer in India is experiencing lower profitability compared to competitors. Analyze and recommend.",
            "key_context": "Market leader with 28% share. Operating costs higher in after-sales service. 6000 exclusive dealers. Service time SLA of 8 hours vs competitors' 3 hours."
        },
        {
            "id": 8,
            "title": "Meal Coupon Company",
            "sector": "Services",
            "difficulty": "Moderate",
            "problem_statement": "A meal coupon company is evaluating a shift from paper coupons to card-based system. Should they make the transition?",
            "key_context": "Earns interest on float. Card system increases convenience but reduces unutilized coupons which are pure profit."
        },
        {
            "id": 9,
            "title": "Commercial Bank",
            "sector": "Banking",
            "difficulty": "Moderate",
            "problem_statement": "An Indian commercial bank has observed a decline in profitability over the last 18-24 months. Identify causes and offer recommendations.",
            "key_context": "Private bank. 2% decline. Credit card customers missing payment reminders causing defaults."
        },
        {
            "id": 10,
            "title": "Battery Manufacturer",
            "sector": "Retail",
            "difficulty": "Moderate",
            "problem_statement": "ABC Batteries' profits have been declining for 6 months. Identify the core issue.",
            "key_context": "D-cell battery sales declining. Competitor launched torch division bundled with batteries."
        },
        {
            "id": 11,
            "title": "Zoom Car",
            "sector": "Services",
            "difficulty": "Moderate",
            "problem_statement": "Zoom Car, a self-drive car rental service, is facing profitability challenges. Help diagnose the issue.",
            "key_context": "Asset utilization and maintenance cost issues."
        },
        {
            "id": 12,
            "title": "Fast Food Chain",
            "sector": "Food & Beverage",
            "difficulty": "Moderate",
            "problem_statement": "A fast food chain has reduced profits over two years. Identify the problem.",
            "key_context": "20 outlets across 3 regions. Bangalore tech park outlets have high hourly payroll costs."
        },
        {
            "id": 13,
            "title": "Lease Fee (Aviation)",
            "sector": "Aviation",
            "difficulty": "Moderate",
            "problem_statement": "An airline is facing profitability pressure from increasing lease fees. Evaluate options.",
            "key_context": "Aircraft leasing costs impacting margins."
        },
        {
            "id": 14,
            "title": "Auto Insurance",
            "sector": "Insurance",
            "difficulty": "Moderate",
            "problem_statement": "An auto insurance company has been facing declining profitability in the last 2 years. Identify reasons.",
            "key_context": "Top 6 player. Claim costs increased. Portfolio mix issue with high-risk customers."
        },
        {
            "id": 15,
            "title": "Apple Exporter",
            "sector": "Agriculture",
            "difficulty": "Moderate",
            "problem_statement": "Large apple orchard in Himachal Pradesh. Profits dropped 15% over two seasons despite stable volumes.",
            "key_context": "Exports to Middle East. Grade mix deterioration (70% to 55% A-grade). Spoilage increased from 5% to 12%."
        },
        {
            "id": 16,
            "title": "Oil Distributor (Petrol Pump)",
            "sector": "Oil & Gas",
            "difficulty": "Moderate",
            "problem_statement": "Oil distributor owns 4 petrol pumps. One pump has constant profits for years. Diagnose and recommend.",
            "key_context": "Need to increase convenience store revenue. 30% of petrol customers visit store."
        },
        {
            "id": 17,
            "title": "Fishing Company",
            "sector": "Fishing",
            "difficulty": "Moderate",
            "problem_statement": "A fishing company faced 15% profit decline. Find out why.",
            "key_context": "Based in Goa. Small premium fish sales declining. Government imposed net size restrictions."
        },
        {
            "id": 18,
            "title": "Chartered Flight Operator",
            "sector": "Aviation",
            "difficulty": "Challenging",
            "problem_statement": "Chartered plane operator with declining profits of 5-10% over past year. Evaluate.",
            "key_context": "Serves HNIs and corporates. Relationship managers taking 7 days vs competitors' 2-3 days. High RM attrition."
        },
        {
            "id": 19,
            "title": "Fast Food Industry (Burger Chain)",
            "sector": "Food & Beverage",
            "difficulty": "Challenging",
            "problem_statement": "Famous burger chain in India. Reduced profits over two years in specific locations.",
            "key_context": "Bangalore tech park outlets problematic. High hourly wages in tech parks."
        },
        {
            "id": 20,
            "title": "Textile Retail Company",
            "sector": "Retail",
            "difficulty": "Challenging",
            "problem_statement": "Leading textile company experiencing decline in return on capital. Analyze why.",
            "key_context": "Menswear and womenswear retail. Working capital increased due to trade payables reduction."
        },
        {
            "id": 21,
            "title": "Beverage Manufacturer",
            "sector": "Food Processing",
            "difficulty": "Challenging",
            "problem_statement": "Leading beverage manufacturer experiencing 5-10% decline in profitability over 1-2 years.",
            "key_context": "Manufactures fruit juices and beer. Beer segment decline. Processing costs higher."
        },
        {
            "id": 22,
            "title": "Steel Industry",
            "sector": "Steel",
            "difficulty": "Challenging",
            "problem_statement": "Steel company facing profitability pressures. Diagnose the root cause.",
            "key_context": "Commodity pricing and capacity utilization issues."
        },
        {
            "id": 23,
            "title": "Grocery Retail Store",
            "sector": "Retail",
            "difficulty": "Challenging",
            "problem_statement": "A grocery retail chain is facing declining profitability. Identify the cause.",
            "key_context": "Competition from quick commerce and organized retail."
        },
        {
            "id": 24,
            "title": "Restaurant Company",
            "sector": "Food & Beverage",
            "difficulty": "Challenging",
            "problem_statement": "A restaurant chain is experiencing profitability challenges. Help diagnose.",
            "key_context": "Multi-location operations with varying performance."
        },
        {
            "id": 25,
            "title": "Air India vs Indigo",
            "sector": "Aviation",
            "difficulty": "Challenging",
            "problem_statement": "Compare profitability of Air India versus Indigo. What explains the difference?",
            "key_context": "Full-service vs low-cost carrier models. Fleet efficiency and load factors."
        }
    ]
}

interview_sessions = {}

class AudioFirstInterviewer:
    def __init__(self, case_data):
        self.case = case_data
        self.conversation = []
        self.stage = "introduction"
        self.question_count = 0
        
        if model:
            system_instruction = f"""You are conducting a FAST-PACED professional case interview.

CASE: {case_data['title']}
PROBLEM: {case_data['problem_statement']}
CONTEXT: {case_data.get('key_context', '')}

CRITICAL INSTRUCTIONS:
- KEEP RESPONSES SHORT (2-3 sentences max)
- Be CONCISE and DIRECT
- Speak naturally as if talking to a colleague
- Use simple American English
- Provide facts quickly when asked
- No long explanations - be brief!
- Encourage and move forward quickly

Be professional, fast, and helpful."""
            
            self.chat = model.start_chat(history=[])
            self.system_instruction = system_instruction
        else:
            self.chat = None
    
    def start(self):
        """Short, fast opening"""
        greeting = f"""Hello! Let's get started with your case interview.

{self.case['problem_statement']}

Take a moment to think, then ask me any clarifying questions you have."""
        
        self.conversation.append({"role": "interviewer", "text": greeting})
        return {
            "response": greeting,
            "stage": "clarification",
            "should_speak": True
        }
    
    def respond(self, candidate_message):
        """Fast response generation"""
        self.question_count += 1
        self.conversation.append({"role": "candidate", "text": candidate_message})
        
        self._update_stage(candidate_message)
        
        if self.chat:
            try:
                prompt = f"""{self.system_instruction}

STAGE: {self.stage} | QUESTION #{self.question_count}

Candidate: "{candidate_message}"

Respond in 2-3 SHORT sentences. Be quick and direct!"""
                
                response = self.chat.send_message(prompt)
                response_text = response.text
            except Exception as e:
                print(f"Error: {e}")
                response_text = self._fallback_response(candidate_message)
        else:
            response_text = self._fallback_response(candidate_message)
        
        response_text = self._audio_friendly(response_text)
        
        self.conversation.append({"role": "interviewer", "text": response_text})
        
        return {
            "response": response_text,
            "stage": self.stage,
            "question_count": self.question_count,
            "should_speak": True
        }
    
    def _fallback_response(self, message):
        """Quick fallback responses"""
        msg_lower = message.lower()
        
        if "revenue" in msg_lower or "cost" in msg_lower:
            return "Good question. The issue is on the cost side primarily."
        
        if "structure" in msg_lower or "framework" in msg_lower:
            return "Sounds good. Walk me through your structure."
        
        return "Interesting. Tell me more about your thinking there."
    
    def _audio_friendly(self, text):
        """Clean up text for better speech"""
        text = text.replace('**', '').replace('*', '').replace('#', '')
        text = text.replace('30,000', 'thirty thousand')
        text = text.replace('50,000', 'fifty thousand')
        return text
    
    def _update_stage(self, message):
        """Track stages"""
        msg_lower = message.lower()
        
        if self.stage == "clarification":
            if any(w in msg_lower for w in ["structure", "framework", "approach"]):
                self.stage = "structuring"
        elif self.stage == "structuring":
            if any(w in msg_lower for w in ["analyze", "examine", "look at"]):
                self.stage = "analysis"
        elif self.stage == "analysis":
            if self.question_count > 6 or "recommend" in msg_lower:
                self.stage = "recommendation"
    
    def get_summary(self):
        """Performance summary"""
        topics = set()
        for msg in self.conversation:
            text = msg["text"].lower()
            if "cost" in text or "revenue" in text:
                topics.add("profitability")
            if "competitor" in text:
                topics.add("competition")
            if "customer" in text:
                topics.add("customer")
        
        score = min(100, (len(topics) * 20) + (self.question_count * 3))
        
        return {
            "questions_asked": self.question_count,
            "topics_covered": list(topics),
            "stage_reached": self.stage,
            "performance_score": score,
            "case_title": self.case["title"]
        }

# API Routes (same as before, keeping them concise)
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/categories', methods=['GET'])
def get_categories():
    return jsonify({
        "Profitability": {
            "count": len(CASE_DATABASE["Profitability"]),
            "cases": [
                {
                    "id": c["id"],
                    "title": c["title"],
                    "sector": c["sector"],
                    "difficulty": c["difficulty"]
                }
                for c in CASE_DATABASE["Profitability"]
            ]
        }
    })

@app.route('/api/start_interview', methods=['POST'])
def start_interview():
    try:
        data = request.json
        case_id = data.get('case_id')
        
        case = next((c for c in CASE_DATABASE["Profitability"] if c["id"] == case_id), None)
        
        if not case:
            return jsonify({"error": "Case not found"}), 404
        
        session_id = f"audio_{case_id}_{int(datetime.now().timestamp())}"
        interviewer = AudioFirstInterviewer(case)
        interview_sessions[session_id] = interviewer
        
        response = interviewer.start()
        
        return jsonify({
            "session_id": session_id,
            "response": response["response"],
            "stage": response["stage"],
            "case_title": case["title"],
            "should_speak": True
        })
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/api/respond', methods=['POST'])
def respond():
    try:
        data = request.json
        session_id = data.get('session_id')
        message = data.get('message')
        
        if session_id not in interview_sessions:
            return jsonify({"error": "Session not found"}), 404
        
        interviewer = interview_sessions[session_id]
        response = interviewer.respond(message)
        
        return jsonify(response)
        
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/hint', methods=['POST'])
def get_hint():
    data = request.json
    session_id = data.get('session_id')
    
    if session_id not in interview_sessions:
        return jsonify({"error": "Session not found"}), 404
    
    interviewer = interview_sessions[session_id]
    
    hints = {
        "clarification": "Ask about scope. Revenue or cost issue? All products or specific ones?",
        "structuring": "Break it down. Use a profitability framework. Revenue and cost components.",
        "analysis": "Think value chain. Where's the issue? What data would help?",
        "recommendation": "Short-term and long-term actions. What's immediate versus future?"
    }
    
    return jsonify({
        "hint": hints.get(interviewer.stage, "Think systematically about root cause."),
        "should_speak": True
    })

@app.route('/api/end_interview', methods=['POST'])
def end_interview():
    data = request.json
    session_id = data.get('session_id')
    
    if session_id not in interview_sessions:
        return jsonify({"error": "Session not found"}), 404
    
    interviewer = interview_sessions[session_id]
    summary = interviewer.get_summary()
    
    del interview_sessions[session_id]
    
    return jsonify(summary)

if __name__ == '__main__':
    print("🎤 Audio-First AI Case Interviewer (FAST MODE)")
    print(f"📊 {len(CASE_DATABASE['Profitability'])} Profitability Cases")
    print(f"🤖 Gemini: {'✅ Active' if GEMINI_API_KEY else '⚠️ Fallback'}")
    app.run(debug=True, port=5000, host='0.0.0.0')
