import json
import os
from dotenv import load_dotenv
from groq import Groq
import pdfplumber
from pdf2image import convert_from_path
import pytesseract
# from pptx import Presentation
# from docx import Document
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.platypus.flowables import HRFlowable
from datetime import datetime
import io

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


# Business advisor function using latest zim_business_data.json
def get_latest_zim_business_data():
    dataset_path = os.path.join(os.path.dirname(__file__), 'dataset', 'zim_business_data.json')
    with open(dataset_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data[-1]  # Get the latest snapshot

def generate_custom_business_advice(question):
        latest_data = get_latest_zim_business_data()
        prompt = f"""
    You are a Zimbabwean business advisor.
    Here are the latest business conditions:
    USD/ZWL rate: {latest_data['usd_to_zwl']}
    Inflation rate: {latest_data['inflation_rate']}%
    Recent events: {', '.join(latest_data['events'])}
    Trending industries: {', '.join(latest_data['trending_industries'])}

    User question: {question}

    Based on this data and the user's question, provide specific business advice, ideas, or guidance. Explain your reasoning and mention any risks or opportunities relevant to the question.
    """
        try:
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": "You are a Zimbabwean business advisor."},
                    {"role": "user", "content": prompt}
                ],
                temperature=1,
                max_tokens=1000,
                top_p=1,
                stream=True,
            )
            result = ""
            for chunk in completion:
                result += chunk.choices[0].delta.content or ""
            return result
        except Exception as e:
            print(f"Error generating custom business advice with Groq: {e}")
            return None


# Personalized business advice using user's profile data
def generate_personalized_business_advice(question, user_profile):
    latest_data = get_latest_zim_business_data()
    
    # Build profile context
    profile_context = f"""
User Profile:
- Name: {user_profile.get('name', 'N/A')}
- Age: {user_profile.get('age', 'N/A')}
- Investment Goals: {user_profile.get('investment_goals', 'N/A')}
- Risk Tolerance: {user_profile.get('risk_tolerance', 'medium').upper()}
- Dynamic Answers: {user_profile.get('dynamic_answers', {})}
"""
    
    prompt = f"""
You are a Zimbabwean business advisor providing personalized advice.

Current Economic Context:
USD/ZWL rate: {latest_data['usd_to_zwl']}
Inflation rate: {latest_data['inflation_rate']}%
Recent events: {', '.join(latest_data['events'])}
Trending industries: {', '.join(latest_data['trending_industries'])}

{profile_context}

User Question: {question}

Based on the user's profile, current economic conditions, and their specific question, provide tailored business advice. Consider their age, risk tolerance, investment goals, and previous answers when making recommendations. Be specific and practical.
"""
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a Zimbabwean business advisor providing personalized advice based on user profiles."},
                {"role": "user", "content": prompt}
            ],
            temperature=1,
            max_tokens=1200,
            top_p=1,
            stream=True,
        )
        result = ""
        for chunk in completion:
            result += chunk.choices[0].delta.content or ""
        return result
    except Exception as e:
        print(f"Error generating personalized business advice with Groq: {e}")
        return None


# Generate personalized investment recommendations
def generate_investment_recommendations(user_profile):
    latest_market_data = get_latest_market_data()
    latest_business_data = get_latest_zim_business_data()
    
    profile_context = f"""
User Profile:
- Name: {user_profile.get('name', 'N/A')}
- Age: {user_profile.get('age', 'N/A')}
- Investment Goals: {user_profile.get('investment_goals', 'N/A')}
- Risk Tolerance: {user_profile.get('risk_tolerance', 'medium').upper()}
- Dynamic Answers: {user_profile.get('dynamic_answers', {})}
"""
    
    prompt = f"""
You are a Zimbabwean investment advisor creating a personalized portfolio recommendation.

Current Market Data: {latest_market_data['stocks']}
Economic Context:
USD/ZWL rate: {latest_business_data['usd_to_zwl']}
Inflation rate: {latest_business_data['inflation_rate']}%
Trending industries: {', '.join(latest_business_data['trending_industries'])}

{profile_context}

Create a detailed investment portfolio recommendation with:
1. 3-5 specific investment suggestions (stocks, bonds, commodities, etc.)
2. Recommended allocation percentages (must total 100%)
3. Brief reasoning for each recommendation
4. Consider the user's risk tolerance, age, and goals

Format as JSON:
[
  {{"asset_name": "Asset Name", "type": "stock/bond/commodity/etc", "allocation": 30, "reasoning": "Why this investment"}},
  ...
]
"""
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a Zimbabwean investment advisor. Respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1500,
            top_p=1,
            stream=True,
        )
        result = ""
        for chunk in completion:
            result += chunk.choices[0].delta.content or ""
        return result
    except Exception as e:
        print(f"Error generating investment recommendations: {e}")
        return None


# Generate mock performance data for charts
def generate_performance_data(risk_tolerance, months=12):
    import random
    from datetime import datetime, timedelta
    
    base_return = {'low': 0.5, 'medium': 1.0, 'high': 1.5}[risk_tolerance]
    volatility = {'low': 0.5, 'medium': 1.5, 'high': 3.0}[risk_tolerance]
    
    performance_data = []
    current_value = 100000  # Starting value
    
    for i in range(months):
        date = datetime.now() - timedelta(days=30*(months-i))
        
        # Random monthly return based on risk tolerance
        monthly_return = base_return + random.uniform(-volatility, volatility)
        current_value = current_value * (1 + monthly_return/100)
        
        performance_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'value': round(current_value, 2),
            'return_pct': round(monthly_return, 2)
        })
    
    return performance_data


# Scenario simulation
def simulate_market_scenarios(current_portfolio_value, scenario_type, impact_percentage):
    scenarios = {
        'market_crash': {
            'description': f'Market drops {abs(impact_percentage)}%',
            'new_value': current_portfolio_value * (1 + impact_percentage/100),
            'impact': impact_percentage,
            'recovery_time': '6-12 months (historically)'
        },
        'market_boom': {
            'description': f'Market gains {abs(impact_percentage)}%',
            'new_value': current_portfolio_value * (1 + impact_percentage/100),
            'impact': impact_percentage,
            'recovery_time': 'Immediate gains'
        },
        'inflation_spike': {
            'description': f'Inflation increases by {abs(impact_percentage)}%',
            'new_value': current_portfolio_value * (1 - abs(impact_percentage)/200),  # Reduced impact
            'impact': -abs(impact_percentage)/2,
            'recovery_time': '12-18 months'
        }
    }
    
    return scenarios.get(scenario_type, {
        'description': f'Custom scenario: {impact_percentage}% impact',
        'new_value': current_portfolio_value * (1 + impact_percentage/100),
        'impact': impact_percentage,
        'recovery_time': 'Variable'
    })

def generate_business_advice():
    latest_data = get_latest_zim_business_data()
    prompt = f"""
You are a Zimbabwean business advisor.
Here are the latest business conditions:
USD/ZWL rate: {latest_data['usd_to_zwl']}
Inflation rate: {latest_data['inflation_rate']}%
Recent events: {', '.join(latest_data['events'])}
Trending industries: {', '.join(latest_data['trending_industries'])}

Based on this data, give 3 profitable business ideas for Zimbabwe, explain why each is viable, and suggest starting tips. Talk about risks too
"""
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a Zimbabwean business advisor."},
                {"role": "user", "content": prompt}
            ],
            temperature=1,
            max_tokens=1000,
            top_p=1,
            stream=True,
        )
        result = ""
        for chunk in completion:
            result += chunk.choices[0].delta.content or ""
        return result
    except Exception as e:
        print(f"Error generating business advice with Groq: {e}")
        return None
    

# Investment advisor function using latest market data

def get_latest_market_data():
    dataset_path = os.path.join(os.path.dirname(__file__), 'dataset', 'market_data.json')
    with open(dataset_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data[-1]  # Get the latest snapshot

def generate_investment_advice():
    latest_snapshot = get_latest_market_data()
    stocks_today = latest_snapshot["stocks"]
    prompt = f"""
You are an AI investment advisor.
Here is today's market data: {stocks_today}
Give 3 investment recommendations with reasoning for a small-scale Zimbabwean investor.
"""
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are an AI investment advisor."},
                {"role": "user", "content": prompt}
            ],
            temperature=1,
            max_tokens=1000,
            top_p=1,
            stream=True,
        )
        result = ""
        for chunk in completion:
            result += chunk.choices[0].delta.content or ""
        return result
    except Exception as e:
        print(f"Error generating investment advice with Groq: {e}")
        return None



# PDF Report Generation
def generate_investment_report_pdf(client_profile, portfolio, recommendations, performance_data):
    """Generate a comprehensive PDF investment report"""
    buffer = io.BytesIO()
    
    # Create PDF document
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    # Get styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        textColor=colors.darkblue,
        alignment=1  # Center alignment
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceAfter=12,
        textColor=colors.darkblue,
        leftIndent=0
    )
    
    # Story list to hold all elements
    story = []
    
    # Title
    story.append(Paragraph("Investment Advisory Report", title_style))
    story.append(Spacer(1, 20))
    
    # Client Information Section
    story.append(Paragraph("Client Profile", heading_style))
    story.append(HRFlowable(width="100%", thickness=1, lineCap='round', color=colors.darkblue))
    story.append(Spacer(1, 12))
    
    # Client profile table
    client_data = [
        ['Client Name:', client_profile['name']],
        ['Age:', str(client_profile['age'])],
        ['Risk Tolerance:', client_profile['risk_tolerance'].title()],
        ['Investment Goals:', client_profile['investment_goals']],
        ['Profile Created:', client_profile['created_at'][:10]],
    ]
    
    client_table = Table(client_data, colWidths=[2*inch, 4*inch])
    client_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.darkblue),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(client_table)
    story.append(Spacer(1, 20))
    
    # Portfolio Summary Section
    story.append(Paragraph("Portfolio Summary", heading_style))
    story.append(HRFlowable(width="100%", thickness=1, lineCap='round', color=colors.darkblue))
    story.append(Spacer(1, 12))
    
    portfolio_data = [
        ['Total Portfolio Value:', f"${float(portfolio['total_value']):,.2f}"],
        ['Cash Balance:', f"${float(portfolio['cash_balance']):,.2f}"],
        ['Invested Amount:', f"${float(portfolio['total_value']) - float(portfolio['cash_balance']):,.2f}"],
        ['Last Updated:', portfolio['last_updated'][:10]],
    ]
    
    portfolio_table = Table(portfolio_data, colWidths=[2*inch, 4*inch])
    portfolio_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.darkblue),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(portfolio_table)
    story.append(Spacer(1, 20))
    
    # Investment Recommendations Section
    story.append(Paragraph("Investment Recommendations", heading_style))
    story.append(HRFlowable(width="100%", thickness=1, lineCap='round', color=colors.darkblue))
    story.append(Spacer(1, 12))
    
    # Create a smaller font style for table content
    table_style = ParagraphStyle(
        'TableText',
        parent=styles['Normal'],
        fontSize=8,
        leading=10,
        wordWrap='LTR'
    )
    
    # Recommendations table with better text handling
    rec_data = [['Asset Name', 'Type', 'Allocation %', 'Investment Reasoning']]
    
    for rec in recommendations:
        # Create properly formatted paragraphs for each cell
        asset_name = Paragraph(rec['asset_name'], table_style)
        rec_type = Paragraph(rec['recommendation_type'].title(), table_style)
        allocation = Paragraph(f"{rec['recommended_allocation']:.1f}%", table_style)
        
        # Handle long reasoning text with proper wrapping
        reasoning_text = rec['reasoning']
        # Split long sentences for better wrapping
        if len(reasoning_text) > 150:
            sentences = reasoning_text.split('. ')
            if len(sentences) > 2:
                reasoning_text = '. '.join(sentences[:2]) + '...'
        
        reasoning = Paragraph(reasoning_text, table_style)
        
        rec_data.append([asset_name, rec_type, allocation, reasoning])
    
    # Create table with adjusted dimensions
    recommendations_table = Table(rec_data, colWidths=[1.6*inch, 1.0*inch, 0.7*inch, 2.7*inch], repeatRows=1)
    recommendations_table.setStyle(TableStyle([
        # Header styling
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        
        # Content styling
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        
        # Padding and spacing
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        
        # Borders and backgrounds
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        
        # Special handling for reasoning column
        ('LEFTPADDING', (3, 0), (3, -1), 4),
        ('RIGHTPADDING', (3, 0), (3, -1), 4),
    ]))
    
    story.append(recommendations_table)
    story.append(Spacer(1, 20))
    
    # Expected Returns Section
    story.append(Paragraph("Performance Analysis & Expected Returns", heading_style))
    story.append(HRFlowable(width="100%", thickness=1, lineCap='round', color=colors.darkblue))
    story.append(Spacer(1, 12))
    
    # Calculate expected returns based on performance data
    if performance_data:
        latest_value = performance_data[-1]['value']
        initial_value = performance_data[0]['value']
        total_return = ((latest_value - initial_value) / initial_value) * 100
        
        monthly_returns = [data['return_pct'] for data in performance_data if data['return_pct'] != 0]
        avg_monthly_return = sum(monthly_returns) / len(monthly_returns) if monthly_returns else 0
        annualized_return = avg_monthly_return * 12
        
        returns_data = [
            ['Current Portfolio Performance:', ''],
            ['Total Return (12 months):', f"{total_return:.2f}%"],
            ['Average Monthly Return:', f"{avg_monthly_return:.2f}%"],
            ['Annualized Expected Return:', f"{annualized_return:.2f}%"],
            ['', ''],
            ['Projected Values:', ''],
            ['1 Year Projection:', f"${latest_value * (1 + annualized_return/100):,.2f}"],
            ['3 Year Projection:', f"${latest_value * ((1 + annualized_return/100) ** 3):,.2f}"],
            ['5 Year Projection:', f"${latest_value * ((1 + annualized_return/100) ** 5):,.2f}"],
        ]
    else:
        returns_data = [
            ['Expected Returns:', 'Based on risk tolerance and market conditions'],
            ['Conservative Estimate:', '5-8% annually'],
            ['Moderate Estimate:', '8-12% annually'],
            ['Aggressive Estimate:', '12-18% annually'],
        ]
    
    returns_table = Table(returns_data, colWidths=[2.5*inch, 3.5*inch])
    returns_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.darkblue),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(returns_table)
    story.append(Spacer(1, 20))
    
    # Risk Analysis Section
    story.append(Paragraph("Risk Analysis", heading_style))
    story.append(HRFlowable(width="100%", thickness=1, lineCap='round', color=colors.darkblue))
    story.append(Spacer(1, 12))
    
    risk_analysis = get_risk_analysis_text(client_profile['risk_tolerance'])
    story.append(Paragraph(risk_analysis, styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Footer
    story.append(Spacer(1, 30))
    story.append(HRFlowable(width="100%", thickness=1, lineCap='round', color=colors.grey))
    story.append(Spacer(1, 10))
    
    footer_text = f"Report generated on {datetime.now().strftime('%B %d, %Y')} • Investment Advisory System"
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey,
        alignment=1
    )
    story.append(Paragraph(footer_text, footer_style))
    
    # Build PDF
    doc.build(story)
    
    # Get PDF data
    pdf_data = buffer.getvalue()
    buffer.close()
    
    return pdf_data


def get_risk_analysis_text(risk_tolerance):
    """Get risk analysis text based on risk tolerance"""
    risk_texts = {
        'low': """
        <b>Conservative Risk Profile:</b><br/>
        Your investment approach focuses on capital preservation with modest growth. This portfolio is designed to minimize 
        volatility and provide steady, predictable returns. While the potential for high returns is limited, the risk of 
        significant losses is also minimal. This approach is suitable for investors nearing retirement or those who prioritize 
        financial stability over aggressive growth.
        """,
        'medium': """
        <b>Balanced Risk Profile:</b><br/>
        Your investment strategy balances growth potential with risk management. This portfolio combines stable investments 
        with moderate growth opportunities, allowing for reasonable returns while maintaining manageable risk levels. 
        This approach is suitable for investors with medium to long-term investment horizons who can tolerate some 
        market volatility in exchange for higher potential returns than conservative investments.
        """,
        'high': """
        <b>Aggressive Risk Profile:</b><br/>
        Your investment approach prioritizes growth potential and accepts higher volatility. This portfolio is designed to 
        maximize long-term returns through exposure to growth assets and emerging opportunities. While this strategy offers 
        the highest potential returns, it also carries increased risk of short-term losses. This approach is suitable for 
        young investors with long investment horizons who can weather market fluctuations.
        """
    }
    
    return risk_texts.get(risk_tolerance, risk_texts['medium'])

