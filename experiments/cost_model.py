"""Cost model from published AWS pricing inputs (not credit balance).

Prices are explicit inputs with a date/region note so the manuscript can
cite them. Update PRICES from the AWS pricing pages for ap-south-1 on
the day experiments run and record that date in the paper.
"""

# Placeholder defaults: MUST be replaced with dated ap-south-1 prices
# before any cost number enters the manuscript.
PRICES = {
    "region": "ap-south-1",
    "price_date": "UNVERIFIED - fill from AWS pricing pages",
    "lambda_request_usd": 0.20 / 1_000_000,
    "lambda_gb_second_usd": 0.0000166667,
    "s3_put_per_1000_usd": 0.005,
    "s3_get_per_1000_usd": 0.0004,
    "s3_storage_gb_month_usd": 0.023,
    "ec2_hour_usd": 0.0,   # set for chosen instance type
    "rds_hour_usd": 0.0,   # set for chosen instance class
}

def lambda_cost(invocations, memory_mb, avg_duration_sec, prices=PRICES):
    gb_sec = invocations * (memory_mb / 1024) * avg_duration_sec
    return {
        "invocations": invocations, "gb_seconds": round(gb_sec, 3),
        "request_cost_usd": invocations * prices["lambda_request_usd"],
        "compute_cost_usd": gb_sec * prices["lambda_gb_second_usd"],
        "total_usd": invocations * prices["lambda_request_usd"]
                     + gb_sec * prices["lambda_gb_second_usd"],
    }

def batch_cost(hours, service="ec2", prices=PRICES):
    rate = prices[f"{service}_hour_usd"]
    return {"service": service, "hours": hours, "rate_usd": rate,
            "total_usd": hours * rate}

def cost_per_gb(total_usd, input_bytes):
    gb = input_bytes / (1024 ** 3)
    return round(total_usd / gb, 6) if gb else None

if __name__ == "__main__":
    import json
    print(json.dumps(lambda_cost(100, 512, 2.0), indent=2))
    print("price_date:", PRICES["price_date"])
