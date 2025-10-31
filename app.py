

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import google.generativeai as genai
import os
import json
from datetime import datetime
import random

app = Flask(__name__)
CORS(app)

# Configure Gemini API
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(
        model_name='gemini-2.5-flash',
        generation_config={
            'temperature': 0.4,
            'top_p': 0.85,
            'max_output_tokens': 450,
        }
    )
    print(f"✅ Gemini configured (Smart Mode)")
else:
    model = None


CASE_DATABASE = {
    "Profitability": [
        {
            "id": 1, "title": "Beer Manufacturer", "sector": "Food & Beverage", "difficulty": "Easy",
            "problem_statement": "Your client is a beer manufacturing company that operates in India. The cost structure for the company is poor compared to international benchmarks. Find out why.",
            "key_context": "3 plants with 30K bottles capacity each. Competitors produce 50-80K bottles using Chinese machines. Government import restrictions prevent upgrade.",
            "solution_hint": "Government restrictions on Chinese machinery imports preventing capacity upgrade."
        },
        {
            "id": 2, "title": "Diagnostic Center", "sector": "Healthcare", "difficulty": "Easy",
            "problem_statement": "A diagnostic chain in Mumbai with 4 centers has seen a decrease in profitability. Figure out why.",
            "key_context": "Colaba center (45% revenue) affected. Pathology walk-ins down 35-40%. New competitor with 30-40% referral commissions vs 15-20%.",
            "solution_hint": "New competitor capturing referral network with aggressive commissions and faster service."
        },
        {
            "id": 3, "title": "Education Provider", "sector": "Education", "difficulty": "Easy",
            "problem_statement": "An education provider is experiencing declining profitability. Identify the root cause.",
            "key_context": "Online education platform facing competition and pricing pressure.",
            "solution_hint": "Increased competition from free platforms, need to differentiate or reduce costs."
        },
        {
            "id": 4, "title": "Urban Company", "sector": "Consumer Tech", "difficulty": "Easy-Moderate",
            "problem_statement": "Urban Company, a home services platform, is facing profitability challenges. Help them diagnose the issue.",
            "key_context": "Service marketplace with supply-demand dynamics. Worker retention and quality issues.",
            "solution_hint": "High worker churn leading to training costs and quality inconsistency."
        },
        {
            "id": 5, "title": "Home Loan Provider", "sector": "Financial Services", "difficulty": "Moderate",
            "problem_statement": "A home loan provider has seen declining profits. What's causing this?",
            "key_context": "NBFC facing NPA issues and rising cost of funds.",
            "solution_hint": "Increasing NPAs due to poor credit assessment or macroeconomic factors."
        },
        {
            "id": 6, "title": "Port Operator", "sector": "Logistics", "difficulty": "Moderate",
            "problem_statement": "A port operator is experiencing declining profitability. Find the root cause.",
            "key_context": "Container throughput and turnaround time issues affecting revenue.",
            "solution_hint": "Operational inefficiencies leading to lower throughput and revenue."
        },
        {
            "id": 7, "title": "Water Purifier Manufacturer", "sector": "Manufacturing", "difficulty": "Moderate",
            "problem_statement": "A water purifier manufacturer in India is experiencing lower profitability compared to competitors.",
            "key_context": "Market leader 28% share. After-sales service costs high. 6000 dealers. SLA 8hrs vs competitors 3hrs.",
            "solution_hint": "High after-sales service costs due to poor SLA adherence and inefficient service network."
        },
        {
            "id": 8, "title": "Meal Coupon Company", "sector": "Services", "difficulty": "Moderate",
            "problem_statement": "A meal coupon company is evaluating a shift from paper coupons to card-based system. Should they?",
            "key_context": "Earns interest on float. Card increases convenience but reduces unutilized coupons (pure profit).",
            "solution_hint": "Trade-off between convenience (increased usage) vs lost revenue from unutilized coupons."
        },
        {
            "id": 9, "title": "Commercial Bank", "sector": "Banking", "difficulty": "Moderate",
            "problem_statement": "An Indian commercial bank has observed a decline in profitability over 18-24 months.",
            "key_context": "Private bank. 2% decline. Credit card payment reminder issues causing defaults.",
            "solution_hint": "System glitch causing missed payment reminders leading to defaults and write-offs."
        },
        {
            "id": 10, "title": "Battery Manufacturer", "sector": "Retail", "difficulty": "Moderate",
            "problem_statement": "ABC Batteries' profits declining for 6 months. Identify the core issue.",
            "key_context": "D-cell battery sales declining. Competitor launched torch division bundled with batteries.",
            "solution_hint": "Competitor vertical integration capturing battery sales through torch bundling."
        },
        {
            "id": 11, "title": "Zoom Car", "sector": "Services", "difficulty": "Moderate",
            "problem_statement": "Zoom Car, a self-drive car rental service, is facing profitability challenges.",
            "key_context": "Asset utilization and maintenance cost issues.",
            "solution_hint": "Low utilization rates and high maintenance costs eroding margins."
        },
        {
            "id": 12, "title": "Fast Food Chain", "sector": "Food & Beverage", "difficulty": "Moderate",
            "problem_statement": "A fast food chain has reduced profits over two years. Identify the problem.",
            "key_context": "20 outlets across 3 regions. Bangalore tech park outlets have high hourly payroll costs.",
            "solution_hint": "Location-specific wage inflation in tech parks driving up costs."
        },
        {
            "id": 13, "title": "Lease Fee Aviation", "sector": "Aviation", "difficulty": "Moderate",
            "problem_statement": "An airline is facing profitability pressure from increasing lease fees. Evaluate options.",
            "key_context": "Aircraft leasing costs impacting margins.",
            "solution_hint": "Renegotiate leases, consider sale-leaseback, or optimize fleet mix."
        },
        {
            "id": 14, "title": "Auto Insurance", "sector": "Insurance", "difficulty": "Moderate",
            "problem_statement": "An auto insurance company has been facing declining profitability in last 2 years.",
            "key_context": "Top 6 player. Claim costs increased. Portfolio mix issue with high-risk customers.",
            "solution_hint": "Poor underwriting leading to adverse selection of risky customers."
        },
        {
            "id": 15, "title": "Apple Exporter", "sector": "Agriculture", "difficulty": "Moderate",
            "problem_statement": "Large apple orchard in Himachal Pradesh. Profits dropped 15% over two seasons despite stable volumes.",
            "key_context": "Exports to Middle East. Grade mix deteriorated 70% to 55% A-grade. Spoilage 5% to 12%.",
            "solution_hint": "Quality deterioration and increased spoilage reducing realizable value."
        },
        {
            "id": 16, "title": "Oil Distributor Petrol Pump", "sector": "Oil & Gas", "difficulty": "Moderate",
            "problem_statement": "Oil distributor owns 4 petrol pumps. One pump has constant profits for years. Diagnose and recommend.",
            "key_context": "Need to increase convenience store revenue. 30% of petrol customers visit store.",
            "solution_hint": "Optimize convenience store product mix and increase conversion rate."
        },
        {
            "id": 17, "title": "Fishing Company", "sector": "Fishing", "difficulty": "Moderate",
            "problem_statement": "A fishing company faced 15% profit decline. Find out why.",
            "key_context": "Based in Goa. Small premium fish sales declining. Government net size restrictions.",
            "solution_hint": "Regulatory restrictions on net size preventing catch of premium small fish."
        },
        {
            "id": 18, "title": "Chartered Flight Operator", "sector": "Aviation", "difficulty": "Challenging",
            "problem_statement": "Chartered plane operator with declining profits 5-10% over past year. Evaluate.",
            "key_context": "HNIs and corporates. RMs taking 7 days vs competitors 2-3 days. High RM attrition.",
            "solution_hint": "Slow response times losing customers, driven by RM attrition and poor processes."
        },
        {
            "id": 19, "title": "Fast Food Burger Chain", "sector": "Food & Beverage", "difficulty": "Challenging",
            "problem_statement": "Famous burger chain in India. Reduced profits over two years in specific locations.",
            "key_context": "Bangalore tech park outlets problematic. High hourly wages in tech parks.",
            "solution_hint": "Location-specific labor cost inflation in premium areas."
        },
        {
            "id": 20, "title": "Textile Retail Company", "sector": "Retail", "difficulty": "Challenging",
            "problem_statement": "Leading textile company experiencing decline in return on capital. Analyze why.",
            "key_context": "Menswear/womenswear retail. Working capital increased due to trade payables reduction.",
            "solution_hint": "Reduced supplier credit increasing working capital requirements."
        },
        {
            "id": 21, "title": "Beverage Manufacturer", "sector": "Food Processing", "difficulty": "Challenging",
            "problem_statement": "Leading beverage manufacturer experiencing 5-10% decline in profitability over 1-2 years.",
            "key_context": "Fruit juices and beer. Beer segment decline. Processing costs higher.",
            "solution_hint": "Product mix shift towards lower-margin products or cost inflation in key inputs."
        },
        {
            "id": 22, "title": "Steel Industry", "sector": "Steel", "difficulty": "Challenging",
            "problem_statement": "Steel company facing profitability pressures. Diagnose the root cause.",
            "key_context": "Commodity pricing and capacity utilization issues.",
            "solution_hint": "Cyclical downturn affecting prices and volumes."
        },
        {
            "id": 23, "title": "Grocery Retail Store", "sector": "Retail", "difficulty": "Challenging",
            "problem_statement": "A grocery retail chain is facing declining profitability. Identify the cause.",
            "key_context": "Competition from quick commerce and organized retail.",
            "solution_hint": "Margin pressure from discount retailers and convenience loss to quick commerce."
        },
        {
            "id": 24, "title": "Restaurant Company", "sector": "Food & Beverage", "difficulty": "Challenging",
            "problem_statement": "A restaurant chain is experiencing profitability challenges. Help diagnose.",
            "key_context": "Multi-location operations with varying performance.",
            "solution_hint": "Location-specific issues or operational inefficiencies in certain outlets."
        },
        {
            "id": 25, "title": "Air India vs Indigo", "sector": "Aviation", "difficulty": "Challenging",
            "problem_statement": "Compare profitability of Air India versus Indigo. What explains the difference?",
            "key_context": "Full-service vs low-cost carrier models. Fleet efficiency and load factors. Air India has different fleet types, Indigo standardized. New niche routes with low occupancy.",
            "solution_hint": "Fleet standardization, operational efficiency, route optimization, cost structure differences."
        }
    ],
    
    "Market Entry": [
        {
            "id": 26, "title": "Healthcare Test Kit Manufacturer", "sector": "Healthcare", "difficulty": "Easy",
            "problem_statement": "An Australian healthcare test kit manufacturer has decided to enter the Indian market. Advise them on mode of entry and pricing strategies.",
            "key_context": "Makes blood sugar test kits for labs. Market leader in Australia (65% share). India has one major player, rest fragmented.",
            "solution_hint": "Greenfield entry via import. Partner with hospital chains. Cost-plus margin pricing."
        },
        {
            "id": 27, "title": "EV Manufacturer", "sector": "Electric Vehicles", "difficulty": "Easy",
            "problem_statement": "An automotive company is looking to launch into the EV space. Help them decide when they should start EV development.",
            "key_context": "Company commands 50% share in 4-wheeler segment. EV costs 50% more but has 1/3rd running cost of regular car.",
            "solution_hint": "Launch when consumers' lifetime usage exceeds breakeven point based on cost differential."
        },
        {
            "id": 28, "title": "Production House OTT Platform", "sector": "Entertainment OTT", "difficulty": "Easy-Moderate",
            "problem_statement": "A large Tollywood production house wants to create an OTT platform. Should they do so?",
            "key_context": "Based in Andhra Pradesh. Produces best Tollywood movies. Target Telugu-speaking population. Budget-friendly positioning.",
            "solution_hint": "Market size ~0.45 crore subscribers at Rs 50/month. Consider acquiring existing platform instead of building."
        },
        {
            "id": 29, "title": "Online Dating App", "sector": "Consumer Tech", "difficulty": "Moderate",
            "problem_statement": "An online dating company wishes to enter the Indian market. Evaluate the venture.",
            "key_context": "UK-based market leader. Freemium model. India has 2 major players with 80% market share. Similar to Tinder/Bumble.",
            "solution_hint": "Market size ~28Mn users. Target 5-10% market share. Aggressive pricing for user acquisition initially."
        },
        {
            "id": 30, "title": "Skin Care Manufacturer", "sector": "FMCG Personal Care", "difficulty": "Moderate",
            "problem_statement": "A US skin care manufacturer is contemplating whether they should enter India. Prepare a GTM strategy.",
            "key_context": "Sells face creams and serums. Premium segment with natural ingredients. Indian market dominated by 2 firms. Target urban women 18+.",
            "solution_hint": "Market size ~5 crore women. Set up own manufacturing to maintain value proposition."
        },
        {
            "id": 31, "title": "European Airline", "sector": "Aviation", "difficulty": "Moderate-Challenging",
            "problem_statement": "A European airline facing stagnant growth wants to explore Indian market.",
            "key_context": "Low-cost airline, European market leader. Indian domestic market size Rs 50,000 crore, growing at 20%.",
            "solution_hint": "Enter domestic market. Competitive pricing critical. Target 5-10% market share."
        },
        {
            "id": 32, "title": "Coffee Chain Entry", "sector": "Food & Beverage", "difficulty": "Moderate",
            "problem_statement": "An international coffee chain wants to enter tier-2 Indian cities.",
            "key_context": "Premium positioning. Existing presence in metros. Tier-2 cities have growing middle class.",
            "solution_hint": "Evaluate market size, competitive landscape, and localization needs."
        },
        {
            "id": 33, "title": "EdTech Platform", "sector": "Education", "difficulty": "Moderate",
            "problem_statement": "A US-based EdTech platform wants to enter India. Should they?",
            "key_context": "K-12 online learning. Subscription model. India market crowded but growing fast.",
            "solution_hint": "Large market but intense competition. Need strong localization and pricing strategy."
        },
        {
            "id": 34, "title": "Fitness App", "sector": "Health & Wellness", "difficulty": "Moderate",
            "problem_statement": "A fitness tracking app wants to enter emerging markets. Evaluate opportunity.",
            "key_context": "Freemium model. Monetization through premium features and ads.",
            "solution_hint": "Large user base potential but monetization challenges in price-sensitive markets."
        },
        {
            "id": 35, "title": "Cloud Kitchen", "sector": "Food & Beverage", "difficulty": "Moderate",
            "problem_statement": "Should our client start a cloud kitchen business in Mumbai?",
            "key_context": "Lower fixed costs than restaurants. Delivery-only model. High competition.",
            "solution_hint": "Unit economics depend on order volume, delivery costs, and kitchen efficiency."
        },
        {
            "id": 36, "title": "Luxury Hotel Chain", "sector": "Hospitality", "difficulty": "Challenging",
            "problem_statement": "An international luxury hotel chain wants to enter India. Which cities?",
            "key_context": "5-star positioning. High capital requirements. India tourism growing.",
            "solution_hint": "Focus on metros and tourist destinations with strong demand fundamentals."
        },
        {
            "id": 37, "title": "Pharmaceutical Company", "sector": "Healthcare", "difficulty": "Challenging",
            "problem_statement": "A pharma company wants to launch a new drug in India. Entry strategy?",
            "key_context": "Patent-protected drug. Regulatory approval needed. Pricing pressure expected.",
            "solution_hint": "Navigate regulatory landscape, build distribution, and optimize pricing for access."
        }
    ],
    
    "Pricing": [
        {
            "id": 38, "title": "Cow Feed Pricing", "sector": "Agriculture", "difficulty": "Easy",
            "problem_statement": "A client wants to launch cattle feed. What pricing strategy should they adopt?",
            "key_context": "Dairy farmers price-sensitive. Quality affects milk yield. Competitors priced Rs 400-500 per bag.",
            "solution_hint": "Competitive pricing with differentiation on quality/yield improvement."
        },
        {
            "id": 39, "title": "5G Plan Pricing", "sector": "Telecom", "difficulty": "Easy-Moderate",
            "problem_statement": "A telecom operator wants to price their 5G plans. How should they approach it?",
            "key_context": "5G infrastructure just deployed. Limited coverage. Competitors yet to launch.",
            "solution_hint": "Premium pricing initially in covered areas, migrating to value pricing as coverage expands."
        },
        {
            "id": 40, "title": "IPL Team Bidding", "sector": "Sports Entertainment", "difficulty": "Moderate",
            "problem_statement": "Your client wants to bid for a new IPL team. What price should they bid?",
            "key_context": "Revenue from broadcasting, sponsorship, ticket sales. Brand value consideration.",
            "solution_hint": "DCF valuation considering revenue streams, costs, and strategic value."
        },
        {
            "id": 41, "title": "Premium Product Pricing", "sector": "FMCG", "difficulty": "Moderate",
            "problem_statement": "A company wants to price a new premium skincare product. Recommend strategy.",
            "key_context": "Natural ingredients. Premium positioning. Competitors charge Rs 400-500.",
            "solution_hint": "Value-based pricing considering ingredient premium, targeting Rs 1200-1500."
        },
        {
            "id": 42, "title": "Drug Pricing Strategy", "sector": "Pharma", "difficulty": "Moderate",
            "problem_statement": "A pharmaceutical company wants to price a new life-saving drug. How?",
            "key_context": "High R&D costs. Price-sensitive market. Regulatory considerations.",
            "solution_hint": "Tiered pricing balancing affordability, access, and ROI recovery."
        },
        {
            "id": 43, "title": "SaaS Product Pricing", "sector": "Technology", "difficulty": "Moderate-Challenging",
            "problem_statement": "A SaaS startup wants to price their B2B software. What model?",
            "key_context": "Per-user or per-feature pricing. Freemium option. SMB and enterprise segments.",
            "solution_hint": "Freemium with usage-based pricing, separate enterprise tier."
        },
        {
            "id": 44, "title": "Meal Coupon Card Transition", "sector": "Services", "difficulty": "Moderate",
            "problem_statement": "A meal coupon company is evaluating shift from paper to cards. Pricing impact?",
            "key_context": "Earns interest on float. Cards increase convenience but reduce unutilized coupons.",
                "solution_hint": "Model impact on utilization rates vs float income to determine net effect."
    }
],

    "Growth Strategy": [
        
        {
            "id": 45, "title": "Fertilizer Company Growth", "sector": "Agriculture", "difficulty": "Moderate",
            "problem_statement": "A fertilizer company wants to achieve 15% YoY growth. Develop a strategy.",
            "key_context": "Current revenue Rs 1000 crores. Market growing at 5%. Strong brand in 3 states.",
            "solution_hint": "Geographic expansion, new product lines, market share gain through distribution."
        },
        {
            "id": 46, "title": "Newspaper Growth Strategy", "sector": "Media", "difficulty": "Moderate",
            "problem_statement": "A regional newspaper wants to grow circulation and revenue. How?",
            "key_context": "Declining print readership. Digital competition. Strong local brand.",
            "solution_hint": "Digital transformation, hyperlocal content, new revenue streams beyond ads."
        },
        {
            "id": 47, "title": "E-Grocery Platform", "sector": "E-commerce", "difficulty": "Moderate",
            "problem_statement": "An e-grocery platform wants to 3x GMV in 18 months. Strategy?",
            "key_context": "Current GMV Rs 500 crores. 2M active users. AOV Rs 250.",
            "solution_hint": "Increase user base (new cities), frequency (subscriptions), and AOV (upselling)."
        },
        {
            "id": 48, "title": "2-3 Wheeler Company", "sector": "Automotive", "difficulty": "Moderate-Challenging",
            "problem_statement": "A 2-wheeler manufacturer wants to double market share in 3 years. How?",
            "key_context": "Current share 8%. Strong in South, weak in North. EV transition happening.",
            "solution_hint": "Geographic expansion, EV portfolio, dealer network enhancement."
        },
        {
            "id": 49, "title": "Insurance Brokerage", "sector": "Financial Services", "difficulty": "Moderate",
            "problem_statement": "An insurance broker wants aggressive growth. What strategy?",
            "key_context": "Corporate and retail segments. Commission-based model.",
            "solution_hint": "Expand product offerings, digital distribution, corporate partnerships."
        },
        {
            "id": 50, "title": "QSR Chain Expansion", "sector": "Food & Beverage", "difficulty": "Moderate",
            "problem_statement": "A QSR chain wants to grow from 50 to 200 outlets. How?",
            "key_context": "Strong brand. Company-owned model. Tier-1 presence.",
            "solution_hint": "Franchising for Tier-2/3, dark kitchens, menu innovation."
        },
        {
            "id": 51, "title": "Fintech App Growth", "sector": "Financial Services", "difficulty": "Challenging",
            "problem_statement": "A payments app wants to increase DAU from 5M to 20M. Strategy?",
            "key_context": "UPI-based. Monetization through merchant fees and financial products.",
            "solution_hint": "User acquisition campaigns, increase use cases, geographic expansion."
        },
        {
            "id": 52, "title": "Healthcare Chain", "sector": "Healthcare", "difficulty": "Challenging",
            "problem_statement": "A hospital chain wants to grow from 10 to 30 hospitals. Plan?",
            "key_context": "Tertiary care. Asset-heavy model. Strong clinical reputation.",
            "solution_hint": "Asset-light expansion through management contracts, tier-2 cities."
        },
        {
            "id": 53, "title": "EdTech Growth", "sector": "Education", "difficulty": "Challenging",
            "problem_statement": "An online learning platform wants 5x revenue growth. How?",
            "key_context": "K-12 and test prep. Subscription model. Strong in metros.",
            "solution_hint": "Geographic expansion, adjacent categories (upskilling), B2B partnerships."
        },
        {
            "id": 54, "title": "D2C Brand Scaling", "sector": "Consumer Goods", "difficulty": "Challenging",
            "problem_statement": "A D2C personal care brand wants to scale 10x. Strategy?",
            "key_context": "Online-first. Instagram-driven. Premium positioning.",
            "solution_hint": "Omnichannel expansion (retail), product line extensions, international markets."
        },
        {
            "id": 55, "title": "B2B SaaS Growth", "sector": "Technology", "difficulty": "Challenging",
            "problem_statement": "A B2B SaaS company wants to grow ARR from $5M to $50M. How?",
            "key_context": "HR tech product. SMB and mid-market focus. India and Southeast Asia.",
            "solution_hint": "Move upmarket (enterprise), expand geographies, add product modules."
        },
        {
            "id": 56, "title": "Retail Chain Expansion", "sector": "Retail", "difficulty": "Challenging",
            "problem_statement": "A fashion retail chain wants to double stores in 2 years. Approach?",
            "key_context": "20 stores currently. Own manufacturing. Tier-1 city presence.",
            "solution_hint": "Franchising model for tier-2/3, optimize inventory, improve same-store sales."
        },
        {
            "id": 57, "title": "Logistics Company", "sector": "Logistics", "difficulty": "Challenging",
            "problem_statement": "A logistics company wants to grow revenue 3x. Strategy?",
            "key_context": "B2B logistics. Pan-India network. E-commerce and enterprise clients.",
            "solution_hint": "Capacity expansion, value-added services, technology integration."
        },
        {
            "id": 58, "title": "Co-working Space", "sector": "Real Estate", "difficulty": "Challenging",
            "problem_statement": "A co-working operator wants national expansion. Plan?",
            "key_context": "Strong in metros. Enterprise and SMB clients. Flexible workspace model.",
            "solution_hint": "Asset-light expansion, tier-2 cities, corporate partnerships."
        },
        {
            "id": 59, "title": "Agritech Platform", "sector": "Agriculture", "difficulty": "Challenging",
            "problem_statement": "An agritech platform wants to 5x farmer base. How?",
            "key_context": "Input marketplace + advisory. Currently 500K farmers. Focused on 3 states.",
            "solution_hint": "Geographic expansion, credit offerings, output linkage."
        },
        {
            "id": 60, "title": "Fashion E-commerce", "sector": "E-commerce", "difficulty": "Challenging",
            "problem_statement": "A fashion e-commerce platform wants aggressive growth. Strategy?",
            "key_context": "Private label + marketplace. Tier-1 heavy. High returns challenge.",
            "solution_hint": "Tier-2/3 penetration, improve unit economics, expand private label."
        }
    ],
    
    "M&A Due Diligence": [
        {
            "id": 61, "title": "AI Startup Acquisition", "sector": "Technology", "difficulty": "Challenging",
            "problem_statement": "A large tech company is considering acquiring an AI startup. Should they?",
            "key_context": "Target: 100 employees, Rs 50 crore revenue, Rs 10 crore profit. Price Rs 500 crores.",
            "solution_hint": "Evaluate tech synergies, talent, valuation (10x revenue high), integration risks."
        },
        {
            "id": 62, "title": "PE Road Investment", "sector": "Infrastructure", "difficulty": "Challenging",
            "problem_statement": "A PE fund is considering investing in a toll road asset. Conduct due diligence.",
            "key_context": "50km highway, 20-year concession, 10K vehicles/day, toll Rs 100/vehicle.",
            "solution_hint": "Traffic growth, regulatory risks, maintenance costs, competitive routes."
        },
        {
            "id": 63, "title": "Green Power Investment", "sector": "Energy", "difficulty": "Challenging",
            "problem_statement": "Should a company invest in a solar power plant?",
            "key_context": "100 MW plant. 25-year PPA. Capex Rs 500 crores. Tariff Rs 2.5/unit.",
            "solution_hint": "Evaluate IRR, PPA terms, technology risk, financing structure."
        },
        {
            "id": 64, "title": "Restaurant Chain Acquisition", "sector": "Food & Beverage", "difficulty": "Challenging",
            "problem_statement": "A QSR chain wants to acquire a regional player. Due diligence?",
            "key_context": "Target: 30 outlets, Rs 100 crore revenue. Strong brand in 2 states.",
            "solution_hint": "Real estate leases, brand value, integration complexity, growth potential."
        },
        {
            "id": 65, "title": "Pharma Company M&A", "sector": "Pharmaceuticals", "difficulty": "Challenging",
            "problem_statement": "A pharma company wants to acquire a generic drug maker. Evaluate.",
            "key_context": "Target has strong API capabilities. Patent cliff opportunities.",
            "solution_hint": "Product pipeline, regulatory compliance, manufacturing capabilities, synergies."
        },
        {
            "id": 66, "title": "Retail Chain Merger", "sector": "Retail", "difficulty": "Challenging",
            "problem_statement": "Two retail chains want to merge. Assess synergies and risks.",
            "key_context": "Similar formats, different geographies. Combined market leadership.",
            "solution_hint": "Cost synergies (procurement, overheads), revenue synergies, integration challenges."
        },
        {
            "id": 67, "title": "Logistics Company Buy", "sector": "Logistics", "difficulty": "Challenging",
            "problem_statement": "A logistics major wants to acquire a last-mile delivery company.",
            "key_context": "Target has tech platform and delivery fleet. E-commerce focused.",
            "solution_hint": "Technology integration, fleet valuation, client contracts, scalability."
        },
        {
            "id": 68, "title": "Brewery Acquisition", "sector": "Food & Beverage", "difficulty": "Challenging",
            "problem_statement": "An alcohol company wants to acquire a craft brewery. DD?",
            "key_context": "Premium brand, strong in metro bars. Distribution synergies possible.",
            "solution_hint": "Brand value, distribution access, cultural fit, regulatory clearances."
        },
        {
            "id": 69, "title": "EdTech Merger", "sector": "Education", "difficulty": "Challenging",
            "problem_statement": "Two edtech companies are considering merger. Evaluate.",
            "key_context": "Complementary offerings. Overlapping markets. VC-funded.",
            "solution_hint": "User base consolidation, product integration, cash runway, valuation."
        },
        {
            "id": 70, "title": "Hotel Chain Acquisition", "sector": "Hospitality", "difficulty": "Challenging",
            "problem_statement": "A hotel chain wants to acquire distressed properties. Framework?",
            "key_context": "Post-pandemic distressed assets. Asset-light model preferred.",
            "solution_hint": "Asset quality, debt levels, turnaround potential, management contracts."
        },
        {
            "id": 71, "title": "NBFC Acquisition", "sector": "Financial Services", "difficulty": "Challenging",
            "problem_statement": "A bank wants to acquire an NBFC. Due diligence priorities?",
            "key_context": "Target specializes in MSME loans. Strong on-ground presence.",
            "solution_hint": "Asset quality (NPAs), collection efficiency, regulatory compliance, integration."
        },
        {
            "id": 72, "title": "Manufacturing Unit Buy", "sector": "Manufacturing", "difficulty": "Challenging",
            "problem_statement": "A company wants to acquire a competitor's manufacturing unit.",
            "key_context": "Capacity expansion objective. Same product line. Aging machinery.",
            "solution_hint": "Capacity utilization, capex requirements, workforce, supply contracts."
        },
        {
            "id": 73, "title": "Media Company Merger", "sector": "Media", "difficulty": "Challenging",
            "problem_statement": "Two media companies are merging. Synergy assessment?",
            "key_context": "Print and digital portfolios. Ad revenue focus. Overlapping markets.",
            "solution_hint": "Revenue synergies (ad bundling), cost synergies (newsrooms), regulatory."
        },
        {
            "id": 74, "title": "Startup Investment DD", "sector": "Technology", "difficulty": "Challenging",
            "problem_statement": "VC fund evaluating Series B investment in SaaS startup. DD framework?",
            "key_context": "ARR $5M, growing 3x YoY. 50% gross margins. US and India markets.",
            "solution_hint": "Unit economics, TAM, competitive moat, team quality, cap table."
        }
    ],
    
    "Unconventional": [
        {
            "id": 75, "title": "Carbon Credit Fund", "sector": "Sustainability", "difficulty": "Challenging",
            "problem_statement": "A company wants to launch a carbon credit trading fund. Evaluate opportunity.",
            "key_context": "Carbon credits at $50/ton. Voluntary market growing 30% YoY.",
            "solution_hint": "Market growth, regulatory framework, sourcing strategy, pricing volatility."
        },
        {
            "id": 76, "title": "Go Green Strategy", "sector": "Sustainability", "difficulty": "Challenging",
            "problem_statement": "An airline wants to develop sustainability strategy. What should they do?",
            "key_context": "Aviation 2-3% global emissions. SAF costs 3-5x regular fuel.",
            "solution_hint": "Short-term: carbon offsets, fleet optimization. Long-term: SAF adoption."
        },
        {
            "id": 77, "title": "GenAI in Banking", "sector": "Technology", "difficulty": "Challenging",
            "problem_statement": "A bank wants to implement GenAI. Where to start?",
            "key_context": "Customer service, risk assessment, fraud detection use cases.",
            "solution_hint": "Start with customer-facing chatbots, expand to internal processes."
        },
        {
            "id": 78, "title": "Space Tourism", "sector": "Aviation", "difficulty": "Challenging",
            "problem_statement": "Should a company invest in space tourism venture?",
            "key_context": "High capex. Ultra-HNI target segment. Regulatory uncertainties.",
            "solution_hint": "Niche market, extremely high risk, long payback period."
        },
        {
            "id": 79, "title": "Metaverse Strategy", "sector": "Technology", "difficulty": "Challenging",
            "problem_statement": "A retail brand wants metaverse presence. Worth it?",
            "key_context": "Virtual stores, NFTs, virtual fashion. Early stage market.",
            "solution_hint": "Brand experimentation valid but ROI unclear. Small pilot recommended."
        },
        {
            "id": 80, "title": "Gig Economy Platform", "sector": "Services", "difficulty": "Challenging",
            "problem_statement": "Launch a gig economy platform in India. Viability?",
            "key_context": "Multiple players exist. High churn. Regulatory changes possible.",
            "solution_hint": "Differentiation critical. Unit economics challenging. Regulatory risk high."
        },


        {
            "id": 81, "title": "Quantum Computing Investment", "sector": "Technology", "difficulty": "Challenging",
            "problem_statement": "Should a tech company invest in quantum computing research?",
            "key_context": "Nascent technology. High R&D costs. 10+ year horizon.",
            "solution_hint": "Strategic investment for long-term positioning, not near-term returns."
        },
        {
            "id": 82, "title": "Hydrogen Economy", "sector": "Energy", "difficulty": "Challenging",
            "problem_statement": "Evaluate opportunity in green hydrogen production.",
            "key_context": "Government incentives. High production costs currently. Growing demand.",
            "solution_hint": "Government support critical. Focus on industrial applications first."
        },
        {
            "id": 83, "title": "Lab-Grown Meat", "sector": "Food Technology", "difficulty": "Challenging",
            "problem_statement": "Should a food company invest in cultured meat?",
            "key_context": "Regulatory hurdles. High costs. Consumer acceptance uncertain.",
            "solution_hint": "R&D partnership approach. Long regulatory pathway. Niche initial market."
        },
        {
            "id": 84, "title": "Drone Delivery", "sector": "Logistics", "difficulty": "Challenging",
            "problem_statement": "Launch drone delivery service in India?",
            "key_context": "Regulatory restrictions. Infrastructure needs. Use case identification.",
            "solution_hint": "Medical/emergency supplies viable. Commercial widespread use 5+ years out."
        },
        {
            "id": 85, "title": "Esports Investment", "sector": "Gaming", "difficulty": "Challenging",
            "problem_statement": "Should a company invest in esports league?",
            "key_context": "Growing viewership. Sponsorship revenues. Multiple games/formats.",
            "solution_hint": "Youth market engagement. Brand building. Not near-term profitable."
        },
        {
            "id": 86, "title": "Web3 Strategy", "sector": "Technology", "difficulty": "Challenging",
            "problem_statement": "A bank wants Web3 strategy. What to do?",
            "key_context": "Blockchain, crypto, DeFi considerations. Regulatory uncertainty high.",
            "solution_hint": "Pilot projects in remittance, tokenization. Regulatory compliance critical."
        },
        {
            "id": 87, "title": "Vertical Farming", "sector": "Agriculture", "difficulty": "Challenging",
            "problem_statement": "Commercial viability of vertical farming in India?",
            "key_context": "High capex. Energy costs. Premium positioning needed.",
            "solution_hint": "Viable for high-value crops near urban centers. Unit economics challenging."
        },
        {
            "id": 88, "title": "Electric Aviation", "sector": "Aviation", "difficulty": "Challenging",
            "problem_statement": "Should an airline invest in electric aircraft?",
            "key_context": "Technology early stage. Short-haul only. Battery limitations.",
            "solution_hint": "Monitor technology. 10+ years to commercial viability."
        },
        {
            "id": 89, "title": "3D Printing Manufacturing", "sector": "Manufacturing", "difficulty": "Challenging",
            "problem_statement": "Should a manufacturer adopt 3D printing?",
            "key_context": "Prototyping vs production. Material limitations. Cost comparison.",
            "solution_hint": "Prototyping and customization viable now. Mass production selective cases."
        },
        {
            "id": 90, "title": "Autonomous Vehicles", "sector": "Automotive", "difficulty": "Challenging",
            "problem_statement": "Investment in autonomous vehicle technology?",
            "key_context": "L4/L5 autonomy timeline. Regulatory pathway. Use case prioritization.",
            "solution_hint": "Logistics/mining viable sooner than personal vehicles. Long timeline."
        },
        {
            "id": 91, "title": "Circular Economy Model", "sector": "Sustainability", "difficulty": "Challenging",
            "problem_statement": "Transition to circular economy. How?",
            "key_context": "Product take-back. Remanufacturing. New revenue models.",
            "solution_hint": "Start with high-value products. Build reverse logistics. Long-term play."
        },
        {
            "id": 92, "title": "Brain-Computer Interface", "sector": "Healthcare Tech", "difficulty": "Challenging",
            "problem_statement": "Should a medtech company invest in BCI?",
            "key_context": "Early research stage. Medical applications. Regulatory pathway long.",
            "solution_hint": "Medical applications (paralysis) viable path. Consumer years away."
        },
        {
            "id": 93, "title": "Ocean Cleanup Project", "sector": "Sustainability", "difficulty": "Challenging",
            "problem_statement": "Commercial viability of ocean plastic cleanup?",
            "key_context": "High costs. Revenue from recycled plastic. ESG benefits.",
            "solution_hint": "CSR/ESG play. Not commercially viable standalone. Partnership model."
        },
        {
            "id": 94, "title": "Digital Twin Technology", "sector": "Manufacturing", "difficulty": "Challenging",
            "problem_statement": "Should a manufacturer implement digital twins?",
            "key_context": "Virtual factory replication. Predictive maintenance. High implementation cost.",
            "solution_hint": "ROI in complex manufacturing. Start with pilot line. 2-3 year payback."
        },
        {
            "id": 95, "title": "Personalized Medicine", "sector": "Healthcare", "difficulty": "Challenging",
            "problem_statement": "Investment in genomics-based treatment?",
            "key_context": "High costs. Limited insurance coverage. Growing evidence base.",
            "solution_hint": "Oncology viable entry point. Partner with hospitals. Slow adoption."
        },
        {
            "id": 96, "title": "Smart City Project", "sector": "Infrastructure", "difficulty": "Challenging",
            "problem_statement": "Should a company bid for smart city implementation?",
            "key_context": "Government project. Long execution timeline. Technology integration.",
            "solution_hint": "Evaluate government credibility, payment terms, and execution risk."
        },
        {
            "id": 97, "title": "Nuclear Fusion Energy", "sector": "Energy", "difficulty": "Challenging",
            "problem_statement": "Should an energy company invest in fusion research?",
            "key_context": "Decades to commercialization. Huge capex. Breakthrough potential.",
            "solution_hint": "Strategic R&D investment. Not near-term commercial. Long shot bet."
        },
        {
            "id": 98, "title": "Artificial Organs", "sector": "Medtech", "difficulty": "Challenging",
            "problem_statement": "Commercial potential of bioengineered organs?",
            "key_context": "Early research stage. Regulatory pathway complex. Large unmet need.",
            "solution_hint": "Very long timeline. R&D partnership approach. Focus on simpler organs first."
        },
        {
            "id": 99, "title": "Asteroid Mining", "sector": "Space", "difficulty": "Challenging",
            "problem_statement": "Should a mining company explore asteroid mining?",
            "key_context": "Extreme costs. Decades timeline. Technology unproven.",
            "solution_hint": "Not commercially viable for 30+ years. Speculative venture only."
        },
        {
            "id": 100, "title": "Hyperloop Transportation", "sector": "Transportation", "difficulty": "Challenging",
            "problem_statement": "Investment in hyperloop technology?",
            "key_context": "Unproven at scale. High capex. Regulatory challenges.",
            "solution_hint": "Technology risk high. Economics unproven. Monitor but don't invest yet."
        },
        {
            "id": 101, "title": "Synthetic Biology", "sector": "Biotech", "difficulty": "Challenging",
            "problem_statement": "Commercial applications of synthetic biology?",
            "key_context": "Drug development, materials, agriculture applications. Early stage.",
            "solution_hint": "Partner with research institutions. Long development timelines."
        },
        {
            "id": 102, "title": "Nanotechnology Manufacturing", "sector": "Materials", "difficulty": "Challenging",
            "problem_statement": "Should a materials company invest in nanotech?",
            "key_context": "Various applications. Scaling challenges. Safety concerns.",
            "solution_hint": "Targeted applications (coatings, medicine delivery). Not broad-based."
        },
        {
            "id": 103, "title": "Desalination Plant", "sector": "Water", "difficulty": "Challenging",
            "problem_statement": "Commercial viability of seawater desalination?",
            "key_context": "High energy costs. Coastal location needed. Government contracts.",
            "solution_hint": "Viable with government off-take. Energy costs critical. Coastal metros."
        },
        {
            "id": 104, "title": "Floating Solar Farms", "sector": "Renewable Energy", "difficulty": "Challenging",
            "problem_statement": "Should a power company build floating solar?",
            "key_context": "Reservoirs/water bodies. Higher efficiency. Installation challenges.",
            "solution_hint": "Viable on existing water bodies. Better land utilization. Slightly higher cost."
        },
        {
            "id": 105, "title": "Biofuel from Algae", "sector": "Energy", "difficulty": "Challenging",
            "problem_statement": "Commercial viability of algae-based biofuel?",
            "key_context": "High production costs. Scalability issues. Carbon neutral.",
            "solution_hint": "Not cost-competitive yet. R&D stage. Monitor technology progress."
        },
        {
            "id": 106, "title": "Smart Farming IoT", "sector": "Agriculture", "difficulty": "Moderate-Challenging",
            "problem_statement": "Should an agritech company launch IoT sensors?",
            "key_context": "Soil monitoring, irrigation control. Farmer affordability. Data monetization.",
            "solution_hint": "Start with large farms. Subscription model. Data insights key value."
        },
        {
            "id": 107, "title": "Blockchain Supply Chain", "sector": "Logistics", "difficulty": "Challenging",
            "problem_statement": "Implement blockchain for supply chain tracking?",
            "key_context": "Transparency benefits. Integration complexity. Consortium needed.",
            "solution_hint": "Viable for high-value/regulated goods. Needs industry adoption. Pilot first."
        },
        {
            "id": 108, "title": "Virtual Reality Training", "sector": "Education", "difficulty": "Moderate-Challenging",
            "problem_statement": "Should a company invest in VR-based training?",
            "key_context": "Immersive learning. High hardware costs. Specific use cases (medical, pilots).",
            "solution_hint": "Viable for hazardous/expensive training scenarios. B2B model. Niche applications."
        }
    ]
}

interview_sessions = {}

class SmartInterviewer:
    """Interviewer with logical ending detection and RECOMMENDATION NUDGE"""
    
    def __init__(self, case_data):
        self.case = case_data
        self.conversation = []
        self.stage = "introduction"
        self.question_count = 0
        self.solution_keywords_mentioned = 0
        self.candidate_confident = False
        self.recommendations_given = False  # NEW: Track if recommendations discussed
        self.nudge_given = False  # NEW: Track if we've nudged for recommendations
        
        if model:
            system_instruction = f"""You are conducting a professional case interview with LOGICAL ENDINGS and RECOMMENDATION FOCUS.

CASE: {case_data['title']}
PROBLEM: {case_data['problem_statement']}
CONTEXT: {case_data.get('key_context', '')}
SOLUTION DIRECTION: {case_data.get('solution_hint', '')}

CRITICAL INSTRUCTIONS:
1. Keep responses SHORT (2-3 sentences max)
2. Stick to the case context provided - DO NOT invent facts
3. When candidate identifies the RIGHT ANSWER, ACKNOWLEDGE IT
4. After they find root cause, ASK FOR RECOMMENDATIONS if they haven't provided them
5. Provide clear signals when solution is reached: "That's correct", "Exactly right"
6. Don't keep asking "What else?" if they've covered the main points
7. Use American English pronunciation

ENDING CRITERIA - Conclude when:
- Candidate identifies root cause correctly
- Candidate provides reasonable RECOMMENDATIONS
- Analysis is comprehensive enough (~6-10 questions)

RECOMMENDATION PROMPT - Use this when candidate found root cause but hasn't recommended:
"You've identified the key issues well. What recommendations would you suggest to address this problem?"

Be encouraging, fast, and help them reach a logical conclusion WITH recommendations."""
            
            self.chat = model.start_chat(history=[])
            self.system_instruction = system_instruction
        else:
            self.chat = None
    
    def start(self):
        """Short opening"""
        greeting = f"""{self.case['problem_statement']}

Take a moment to think, then ask me any clarifying questions."""
        
        self.conversation.append({"role": "interviewer", "text": greeting})
        return {
            "response": greeting,
            "stage": "clarification",
            "should_speak": True
        }
    
    def respond(self, candidate_message):
        """Smart response with ending detection and RECOMMENDATION NUDGE"""
        self.question_count += 1
        self.conversation.append({"role": "candidate", "text": candidate_message})
        
        msg_lower = candidate_message.lower()
        
        # Check if candidate identified solution
        solution_hint = self.case.get('solution_hint', '').lower()
        solution_words = set(solution_hint.split())
        candidate_words = set(msg_lower.split())
        overlap = len(solution_words.intersection(candidate_words))
        
        if overlap > 3:
            self.solution_keywords_mentioned += 1
        
        # Check if candidate provided recommendations
        if any(phrase in msg_lower for phrase in ['recommend', 'suggestion', 'should', 'propose', 'action', 'implement']):
            if self.question_count > 5:  # Only count as real recommendations after some analysis
                self.recommendations_given = True
        
        # Detect confidence/conclusion signals
        if any(phrase in msg_lower for phrase in ['conclude', 'summary', 'in conclusion', 'to summarize']):
            self.candidate_confident = True
        
        # Update stage
        self._update_stage(msg_lower)
        
        # RECOMMENDATION NUDGE LOGIC
        should_nudge_recommendations = (
            self.solution_keywords_mentioned >= 1 and 
            self.question_count >= 7 and 
            not self.recommendations_given and 
            not self.nudge_given
        )
        
        # Check if interview should end
        should_end = self._should_end_interview()
        
        if self.chat:
            try:
                # Add ending or nudge instruction
                special_instruction = ""
                
                if should_nudge_recommendations:
                    special_instruction = "\n\n⚠️ IMPORTANT: Candidate found root cause but hasn't given recommendations. Ask: 'You've identified the key issues well. What recommendations would you suggest to address this problem?'"
                    self.nudge_given = True
                elif should_end:
                    special_instruction = "\n\n✅ CANDIDATE HAS COMPLETED ANALYSIS WITH RECOMMENDATIONS. Affirm and say: 'Excellent work! That covers the key aspects comprehensively. Let's conclude here.'"
                
                prompt = f"""{self.system_instruction}

STAGE: {self.stage} | QUESTION #{self.question_count}
SOLUTION FOUND: {'Yes' if self.solution_keywords_mentioned >= 1 else 'No'}
RECOMMENDATIONS GIVEN: {'Yes' if self.recommendations_given else 'No'}

Candidate said: "{candidate_message}"

{special_instruction}

Respond in 2-3 SHORT sentences."""
                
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
            "should_speak": True,
            "interview_complete": should_end
        }
    
    def _should_end_interview(self):
        """Detect if interview should end - MUST HAVE RECOMMENDATIONS"""
        # End if: solution found + recommendations given + enough questions
        if self.solution_keywords_mentioned >= 1 and self.recommendations_given and self.question_count >= 8:
            return True
        
        # End if: candidate clearly concluding with recommendations
        if self.candidate_confident and self.recommendations_given and self.question_count >= 6:
            return True
        
        # Safety: End after 12 questions regardless
        if self.question_count >= 12:
            return True
        
        return False
    
    def _fallback_response(self, message):
        """Quick fallback"""
        msg_lower = message.lower()
        
        if "recommend" in msg_lower:
            return "That sounds like a solid approach. You've covered the key aspects well."
        
        if self.solution_keywords_mentioned >= 1 and not self.recommendations_given:
            return "You've identified the issue well. What would you recommend to solve this?"
        
        return "Interesting. Tell me more about your thinking."
    
    def _audio_friendly(self, text):
        """Clean text for speech"""
        text = text.replace('**', '').replace('*', '').replace('#', '')
        text = text.replace('30,000', 'thirty thousand')
        text = text.replace('50,000', 'fifty thousand')
        return text
    
    def _update_stage(self, msg_lower):
        """Track stages"""
        if self.stage == "clarification":
            if any(w in msg_lower for w in ["structure", "framework", "approach"]):
                self.stage = "structuring"
        elif self.stage == "structuring":
            if any(w in msg_lower for w in ["analyze", "examine", "look at"]):
                self.stage = "analysis"
        elif self.stage == "analysis":
            if "recommend" in msg_lower or self.question_count > 8:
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
            if "market" in text:
                topics.add("market_analysis")
        
        # Score bonus if recommendations given
        rec_bonus = 15 if self.recommendations_given else 0
        score = min(100, (len(topics) * 15) + (self.question_count * 4) + (self.solution_keywords_mentioned * 10) + rec_bonus)
        
        solution_quality = "Excellent" if (self.solution_keywords_mentioned >= 1 and self.recommendations_given) else "Good"
        
        return {
            "questions_asked": self.question_count,
            "topics_covered": list(topics),
            "stage_reached": self.stage,
            "performance_score": score,
            "case_title": self.case["title"],
            "solution_quality": solution_quality,
            "recommendations_provided": "Yes" if self.recommendations_given else "No"
        }

# API Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Return all categories with case counts"""
    categories_summary = {}
    
    for category, cases in CASE_DATABASE.items():
        categories_summary[category] = {
            "count": len(cases),
            "cases": [
                {
                    "id": c["id"],
                    "title": c["title"],
                    "sector": c["sector"],
                    "difficulty": c["difficulty"]
                }
                for c in cases
            ]
        }
    
    return jsonify(categories_summary)

@app.route('/api/filters', methods=['GET'])
def get_filters():
    """Return available filters"""
    sectors = set()
    difficulties = set()
    
    for cases in CASE_DATABASE.values():
        for case in cases:
            sectors.add(case["sector"])
            difficulties.add(case["difficulty"])
    
    return jsonify({
        "sectors": sorted(list(sectors)),
        "difficulties": ["Easy", "Easy-Moderate", "Moderate", "Moderate-Challenging", "Challenging"]
    })

@app.route('/api/random_case', methods=['POST'])
def get_random_case():
    """Get random case based on filters"""
    try:
        data = request.json
        category = data.get('category')
        sector = data.get('sector')
        difficulty = data.get('difficulty')
        
        matching_cases = []
        categories_to_search = [category] if category else CASE_DATABASE.keys()
        
        for cat in categories_to_search:
            for case in CASE_DATABASE[cat]:
                if sector and case["sector"] != sector:
                    continue
                if difficulty and case["difficulty"] != difficulty:
                    continue
                matching_cases.append(case)
        
        if not matching_cases:
            return jsonify({"error": "No cases match your filters"}), 404
        
        selected_case = random.choice(matching_cases)
        
        return jsonify({
            "case": selected_case,
            "total_matching": len(matching_cases)
        })
        
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/start_interview', methods=['POST'])
def start_interview():
    try:
        data = request.json
        case_id = data.get('case_id')
        
        case = None
        for cases in CASE_DATABASE.values():
            case = next((c for c in cases if c["id"] == case_id), None)
            if case:
                break
        
        if not case:
            return jsonify({"error": "Case not found"}), 404
        
        session_id = f"smart_{case_id}_{int(datetime.now().timestamp())}"
        interviewer = SmartInterviewer(case)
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
        "clarification": "Ask about scope. Is it revenue or cost issue? Which products/geographies?",
        "structuring": "Break it down systematically. Use relevant framework for this case type.",
        "analysis": "Dig deeper. What data would help? What's the root cause?",
        "recommendation": "Summarize your findings. What are your short-term and long-term recommendations?"
    }
    
    return jsonify({
        "hint": hints.get(interviewer.stage, "Think about the key drivers and provide recommendations."),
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
    total_cases = sum(len(cases) for cases in CASE_DATABASE.values())
    print("🎤 Smart AI Case Interviewer - All Categories + Recommendation Nudge")
    print(f"📊 {total_cases} Total Cases")
    print(f"📂 {len(CASE_DATABASE)} Categories: {', '.join(CASE_DATABASE.keys())}")
    print(f"🤖 Gemini: {'✅ Active' if GEMINI_API_KEY else '⚠️ Fallback'}")
    print(f"✨ Features: Logical Endings + Recommendation Nudge")
    app.run(debug=True, port=5000, host='0.0.0.0')

