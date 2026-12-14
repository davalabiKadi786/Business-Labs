"""Usage and pricing helpers. Configure MODEL_PRICING_JSON for measured-cost estimates."""
import json, os

def estimated_cost(model, usage):
    try:
        rates=json.loads(os.getenv('MODEL_PRICING_JSON','{}'))
        input_rate,output_rate=rates[model]
        return round((int(usage.get('input_tokens',0))*float(input_rate)+int(usage.get('output_tokens',0))*float(output_rate))/1_000_000,8)
    except (ValueError,KeyError,TypeError,IndexError):
        return None

def aggregate(calls):
    return {'calls':len(calls),'input_tokens':sum(int(x.get('usage',{}).get('input_tokens',0)) for x in calls),'output_tokens':sum(int(x.get('usage',{}).get('output_tokens',0)) for x in calls),'cost_usd':round(sum(x['cost_usd'] for x in calls if x.get('cost_usd') is not None),8) if calls and all(x.get('cost_usd') is not None for x in calls) else None,'models':list(dict.fromkeys(x.get('model') for x in calls if x.get('model')))}
