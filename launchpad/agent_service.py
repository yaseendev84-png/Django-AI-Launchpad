import json
import os
from datetime import date, timedelta


# Three specialist agents produce one client-ready campaign.
def demo_campaign(details):
    name = details['business_name']
    category = details['category'].lower()
    city = details['city']
    audience = details['audience']
    offer = details.get('offer', '').strip()
    description = details['description'].strip()
    if 'baker' in category or 'cake' in category or 'food' in category or 'restaurant' in category:
        headline = f'Make every celebration sweeter with {name}'
        benefits = ['Made for meaningful moments', 'Explore our freshly prepared favorites', 'Order easily and ask about availability']
        hook = 'Bring a little delight to your next gathering.'
        palette = 'rose'
    elif 'salon' in category or 'beauty' in category or 'spa' in category:
        headline = f'Your next fresh look starts at {name}'
        benefits = ['Choose the service that suits you', 'Plan your visit with ease', 'Ask our team about available appointments']
        hook = 'A little self-care belongs on the calendar.'
        palette = 'plum'
    elif 'academy' in category or 'education' in category or 'tutor' in category:
        headline = f'Grow your skills with {name}'
        benefits = ['Learning designed around your goals', 'Explore programs and ask questions', 'Take the next step with confidence']
        hook = 'Your next learning milestone could begin today.'
        palette = 'blue'
    else:
        headline = f'Discover what makes {name} different'
        benefits = ['Explore our products and services', 'Find options suited to your needs', 'Connect directly with the business']
        hook = 'A local brand worth getting to know.'
        palette = 'mint'
    cta = 'Ask about availability' if not offer else 'Ask us about this offer'
    strategy = f'Target {audience} in {city}. Start with a clear promise, show only supplied product facts, and invite an inquiry. Do not invent discounts, reviews, awards or guarantees.'
    days = [
        {'day': i, 'task': task} for i, task in enumerate([
            'Introduce the business and who it helps',
            'Show one real product or service detail',
            'Answer one common buyer question',
            'Share a behind-the-scenes idea (requires real media)',
            'Explain how customers can inquire',
            'Highlight a genuine offer, if available',
            'Review leads and improve next week’s messaging',
        ], 1)
    ]
    captions = [
        f'{hook} Meet {name} in {city}. {description[:110]}',
        f'Looking for something relevant to {audience}? Discover {name}. Message us to learn more.',
        f'{offer + ". " if offer else ""}{cta} — {name}, {city}.',
    ]
    kit = {
        'headline': headline,
        'subheadline': f'{name} serves {audience} in {city}. {hook}',
        'about': description,
        'benefits': benefits,
        'cta': cta,
        'captions': captions,
        'whatsapp_message': f'Assalam-o-Alaikum! Welcome to {name}. Thank you for your interest. Tell us what you need and our team can respond.',
        'seven_day_plan': days,
        'palette': palette,
    }
    steps = {
        'analyst': f'BUSINESS: {name}\nCATEGORY: {details["category"]}\nLOCATION: {city}\nCUSTOMERS: {audience}\nVERIFIED INPUT: {description}\nOFFER: {offer or "None provided"}\nGAPS: No independent competitor, customer, pricing or market research was performed.',
        'strategist': strategy,
        'copywriter': 'Demo-mode deterministic template assembled the campaign from the business input. No LLM was called. Use Live CrewAI mode to see actual agent outputs.',
    }
    return kit, steps


def _parse_json(text):
    decoder = json.JSONDecoder()
    for index, char in enumerate(text):
        if char == '{':
            try:
                candidate, _ = decoder.raw_decode(text[index:])
                if isinstance(candidate, dict):
                    return candidate
            except (json.JSONDecodeError, ValueError):
                pass
    raise ValueError('The copywriter did not return a valid JSON object. Please retry with a smaller description.')


def live_crew_campaign(details):
    key = os.getenv('GROQ_API_KEY', '').strip()
    if not key or key.startswith('replace-'):
        raise ValueError('GROQ_API_KEY is missing. Put a valid key in .env or use Classroom Demo mode.')
    from crewai import Agent, Task, Crew, Process, LLM

    llm = LLM(model=f"groq/{os.getenv('CREW_MODEL', 'openai/gpt-oss-20b')}", temperature=0.2, max_tokens=1900)
    analyst = Agent(
        role='Business Analyst',
        goal='Clarify the unique positioning and constraints for the provided business.',
        backstory='A careful analyst who never invents market statistics, competitor information, reviews or product features.',
        llm=llm, allow_delegation=False, verbose=False, max_iter=2,
    )
    strategist = Agent(
        role='Marketing Strategist',
        goal='Develop a practical seven-day marketing approach for the business using only supplied facts.',
        backstory='An ethical small-business campaign strategist focused on clear, useful calls to action.',
        llm=llm, allow_delegation=False, verbose=False, max_iter=2,
    )
    copywriter = Agent(
        role='Campaign Copywriter',
        goal='Create structured campaign copy that can safely populate a fixed Django website template.',
        backstory='A clear, engaging copywriter who avoids invented claims, endorsements, discounts or testimonials.',
        llm=llm, allow_delegation=False, verbose=False, max_iter=2,
    )
    context = json.dumps(details, ensure_ascii=False)
    first = Task(
        description=f'Review ONLY this supplied business information: {context}. Produce a factual positioning brief, target-audience interpretation, value proposition, and unknowns. Do not browse or invent facts.',
        expected_output='Business analysis with supported facts, value proposition, and explicit unknowns.',
        agent=analyst,
    )
    second = Task(
        description='Using the analyst output, design a realistic one-week marketing campaign: value proposition, messaging pillars and seven practical daily activities. Never invent claims, reviews or promotion terms.',
        expected_output='A marketing strategy with seven realistic daily actions and clear customer inquiry goals.',
        agent=strategist, context=[first],
    )
    third = Task(
        description=(
            f'Create a final campaign for this business information: {context}. Use the analysis and marketing strategy. '
            'Return ONLY one JSON object without markdown fencing, with EXACTLY these keys: '
            '"headline" string, "subheadline" string, "about" string, '
            '"benefits" array of exactly 3 short strings, "cta" string, '
            '"captions" array of exactly 3 complete social posts, "whatsapp_message" string, '
            '"seven_day_plan" array of 7 objects with "day" integer 1-7 and "task" short string, '
            '"palette" one of "rose", "plum", "blue", "mint". '
            'Avoid unsupported superlatives, pricing, guarantees, success statistics or testimonials. '
            'Do not create HTML or JavaScript. Keep the JSON valid and values easy for a beginner to understand.'
        ),
        expected_output='A syntactically valid JSON object with all named fields, exactly 3 benefits, exactly 3 captions, and exactly 7 days.',
        agent=copywriter, context=[first, second],
    )
    crew = Crew(agents=[analyst, strategist, copywriter], tasks=[first, second, third],
                process=Process.sequential, memory=False, planning=False,
                verbose=False, cache=False, max_rpm=10)
    result = crew.kickoff()
    outputs = list(getattr(result, 'tasks_output', []) or [])
    if len(outputs) != 3:
        raise ValueError('The live crew did not complete all three steps.')
    parsed = _parse_json(str(outputs[2]))
    kit, _ = demo_campaign(details)
    for field in ['headline', 'subheadline', 'about', 'cta', 'whatsapp_message']:
        if not isinstance(parsed.get(field), str) or not parsed[field].strip():
            raise ValueError(f'The live copywriter produced an invalid {field}. Please retry.')
        kit[field] = parsed[field].strip()[:900]
    for field, expected in [('benefits', 3), ('captions', 3)]:
        items = parsed.get(field)
        if not isinstance(items, list) or len(items) != expected or not all(isinstance(x, str) and x.strip() for x in items):
            raise ValueError(f'The live copywriter must provide exactly {expected} {field}. Please retry.')
        kit[field] = [x.strip()[:400] for x in items]
    days = parsed.get('seven_day_plan')
    if not isinstance(days, list) or len(days) != 7:
        raise ValueError('The live copywriter did not produce seven daily tasks.')
    cleaned_days = []
    for i, row in enumerate(days, 1):
        if not isinstance(row, dict) or not isinstance(row.get('task'), str) or not row['task'].strip():
            raise ValueError('The daily plan contains an invalid entry.')
        cleaned_days.append({'day': i, 'task': row['task'].strip()[:230]})
    kit['seven_day_plan'] = cleaned_days
    kit['palette'] = parsed.get('palette') if parsed.get('palette') in ['rose', 'plum', 'blue', 'mint'] else 'mint'
    steps = {'analyst': str(outputs[0]), 'strategist': str(outputs[1]), 'copywriter': str(outputs[2])}
    return kit, steps


def generate_campaign(details, mode):
    if mode == 'live':
        return live_crew_campaign(details)
    return demo_campaign(details)
