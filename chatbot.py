import os
import re
import json
import sqlite3
import pandas as pd
from groq import Groq
from dotenv import load_dotenv

# ---------------- Config ----------------
DB_FILE = "samarth_data.db"
load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY")
if not API_KEY:
    raise SystemExit("Error: GROQ_API_KEY not found in .env")
MODEL_NAME = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
client = Groq(api_key=API_KEY)
print(f"--- Using Groq Model: {MODEL_NAME} ---")

# ---------------- Canonicalization ----------------
ALIASES = {
    "orissa": "odisha",
    "pondicherry": "puducherry",
    "nct of delhi": "delhi",
    "uttaranchal": "uttarakhand",
    "jammu & kashmir": "jammu and kashmir",
    "jammu and kashmir": "jammu and kashmir",
    "dadra and nagar haveli and daman and diu": "daman and diu",
}


def canon_state(s: str) -> str:
    if s is None:
        return ""
    x = str(s)
    x = re.sub(r"\(.*?\)", "", x)
    x = x.replace("&", "and")
    x = re.sub(r"[^a-zA-Z0-9\s]", " ", x)
    x = re.sub(r"\s+", " ", x).strip().lower()
    x = ALIASES.get(x, x)
    return x


def pretty_state(s: str) -> str:
    return str(s).strip().title()


def parse_args(raw: str) -> dict:
    try:
        return json.loads(raw)
    except:
        try:
            return json.loads(raw.replace("'", '"'))
        except:
            return {}


# ---------------- Helpers: available agri years ----------------
def agri_year_bounds():
    with sqlite3.connect(DB_FILE) as conn:
        df = pd.read_sql_query(
            "SELECT MIN(Year) AS miny, MAX(Year) AS maxy FROM crop_production;", conn
        )
    return int(df.loc[0, "miny"]), int(df.loc[0, "maxy"])


# ---------------- Rainfall ----------------
def get_rainfall_data(states: list[str], years: list[int]) -> str:
    states = [pretty_state(s) for s in states]
    norms = [canon_state(s) for s in states]
    print(f"--- TOOL: get_rainfall_data states={states}, years={years} ---")
    try:
        conn = sqlite3.connect(DB_FILE)
        ph_s = ",".join("?" * len(norms))
        ph_y = ",".join("?" * len(years))
        q = f"""
            SELECT State, StateNorm, Year, Annual_Rainfall
            FROM rainfall
            WHERE StateNorm IN ({ph_s})
              AND Year IN ({ph_y})
            ORDER BY State, Year;
        """
        df = pd.read_sql_query(q, conn, params=tuple(norms + years))
        conn.close()

        if df.empty:
            return f"No rainfall data found for {states} in {years}."

        lines = ["Rainfall", "--------"]
        for i, st in enumerate(states):
            stn = norms[i]
            sub = df[df["StateNorm"] == stn]
            if sub.empty:
                lines.append(f"• {st}: No rainfall data for {years}.")
            else:
                disp = sub["State"].iloc[0]
                lines.append(f"• {disp}")
                for _, r in sub.iterrows():
                    lines.append(
                        f"   - {int(r['Year'])}: {float(r['Annual_Rainfall']):.1f} mm"
                    )
        lines.append("[Source: IMD Area Weighted Annual Rainfall (1901–2015)]")
        return "\n".join(lines)

    except Exception as e:
        return f"Rainfall error: {e}"


# ---------------- Crop: Top N (MT) with year fallback ----------------
def get_top_crops(states: list[str], years: list[int], top_m: int) -> str:
    states = [pretty_state(s) for s in states]
    norms = [canon_state(s) for s in states]
    print(f"--- TOOL: get_top_crops states={states}, years={years}, top_m={top_m} ---")
    try:
        miny, maxy = agri_year_bounds()  # e.g., 2009–2015 for your file
        # Clip years to available range; if nothing remains, pick nearest single year
        usable_years = [y for y in years if miny <= y <= maxy]
        note = ""
        if not usable_years:
            # choose nearest available year to the requested median
            target = sorted(years)[len(years) // 2]
            nearest = max(min(target, maxy), miny)
            usable_years = [nearest]
            note = f"(No crop data for {years}; showing {nearest} instead.)"

        conn = sqlite3.connect(DB_FILE)
        summaries = []
        for i, st in enumerate(states):
            stn = norms[i]
            ph = ",".join("?" * len(usable_years))
            q = f"""
                SELECT CropSimple AS Crop, SUM(ProductionMT) AS Total_Production
                FROM crop_production
                WHERE StateNorm = ?
                  AND Year IN ({ph})
                GROUP BY CropSimple
                ORDER BY Total_Production DESC
                LIMIT ?
            """
            df = pd.read_sql_query(q, conn, params=(stn, *usable_years, top_m))
            if df.empty:
                summaries.append(f"No crop data was available for {st}.")
            else:
                items = [
                    f"{idx+1}. {row['Crop']} ({row['Total_Production']:,.0f} MT)"
                    for idx, row in df.iterrows()
                ]
                span = (
                    f"{min(usable_years)}–{max(usable_years)}"
                    if len(usable_years) > 1
                    else f"{usable_years[0]}"
                )
                summaries.append(
                    f"The top {top_m} crops in {st} for {span} were: " + " ".join(items)
                )
        conn.close()

        header = "Top Crops\n---------\n"
        if note:
            header += note + "\n"
        return (
            header
            + "\n".join(summaries)
            + "\n[Source: State/UT-wise Production of Principal Crops (2009–2015)]"
        )

    except Exception as e:
        return f"Crops error: {e}"


# ---------------- Crop: Total sum (MT) ----------------
def get_total_crop_production(states: list[str], years: list[int]) -> str:
    states = [pretty_state(s) for s in states]
    norms = [canon_state(s) for s in states]
    print(f"--- TOOL: get_total_crop_production states={states}, years={years} ---")
    try:
        conn = sqlite3.connect(DB_FILE)
        rows = []
        for i, st in enumerate(states):
            stn = norms[i]
            ph = ",".join("?" * len(years))
            q = f"""
                SELECT SUM(ProductionMT) AS Total
                FROM crop_production
                WHERE StateNorm = ?
                  AND Year IN ({ph});
            """
            df = pd.read_sql_query(q, conn, params=(stn, *years))
            total = (
                float(df.loc[0, "Total"])
                if not df.empty and pd.notna(df.loc[0, "Total"])
                else 0.0
            )
            rows.append((st, total))
        conn.close()

        lines = ["Total Crop Production", "---------------------"]
        if len(years) == 1:
            for st, total in rows:
                lines.append(f"• {st}: {total:,.0f} MT (total in {years[0]})")
        else:
            span = f"{min(years)}–{max(years)}"
            for st, total in rows:
                lines.append(f"• {st}: {total:,.0f} MT (total across {span})")

        lines.append(
            "[Source: State/UT-wise Production of Principal Crops (2009–2015)]"
        )
        return "\n".join(lines)

    except Exception as e:
        return f"Total crops error: {e}"


# ---------------- NEW: Rainfall vs Total Crop correlation (Pearson r) over last N years ----------------
def get_rainfall_crop_correlation(state: str, last_n: int) -> str:
    state_disp = pretty_state(state)
    stn = canon_state(state)
    print(
        f"--- TOOL: get_rainfall_crop_correlation state={state_disp}, last_n={last_n} ---"
    )
    try:
        with sqlite3.connect(DB_FILE) as conn:
            # latest common year available in both tables for the state
            y_r = pd.read_sql_query(
                "SELECT MAX(Year) AS y FROM rainfall WHERE StateNorm = ?",
                conn,
                params=(stn,),
            )
            y_c = pd.read_sql_query(
                "SELECT MAX(Year) AS y FROM crop_production WHERE StateNorm = ?",
                conn,
                params=(stn,),
            )
            if (
                y_r.empty
                or pd.isna(y_r.loc[0, "y"])
                or y_c.empty
                or pd.isna(y_c.loc[0, "y"])
            ):
                return f"No data available for {state_disp}."

            ymax = int(min(y_r.loc[0, "y"], y_c.loc[0, "y"]))
            ymin = ymax - int(last_n) + 1

            rain = pd.read_sql_query(
                """
                SELECT Year, Annual_Rainfall AS rain
                FROM rainfall
                WHERE StateNorm = ? AND Year BETWEEN ? AND ?
                ORDER BY Year
            """,
                conn,
                params=(stn, ymin, ymax),
            )

            crops = pd.read_sql_query(
                """
                SELECT Year, SUM(ProductionMT) AS prod
                FROM crop_production
                WHERE StateNorm = ? AND Year BETWEEN ? AND ?
                GROUP BY Year
                ORDER BY Year
            """,
                conn,
                params=(stn, ymin, ymax),
            )

        df = pd.merge(rain, crops, on="Year", how="inner").dropna()
        if len(df) < 3:
            return f"Insufficient overlapping years for {state_disp} between {ymin}–{ymax}."

        r = float(df["rain"].corr(df["prod"]))

        def interp(val):
            a = abs(val)
            if a >= 0.7:
                return "strong"
            if a >= 0.4:
                return "moderate"
            if a >= 0.2:
                return "weak"
            return "very weak/none"

        sign = "positive" if r >= 0 else "negative"
        lines = [
            f"Rainfall ↔ Crop Production Correlation — {state_disp}",
            "-----------------------------------------------",
            f"Years used: {df['Year'].min()}–{df['Year'].max()} (n={len(df)})",
            f"Pearson r = {r:.2f} ({interp(r)} {sign} relationship)",
            "[Source: IMD Area Weighted Annual Rainfall (1901–2015)]",
            "[Source: State/UT-wise Production of Principal Crops (2009–2015)]",
        ]
        return "\n".join(lines)

    except Exception as e:
        return f"Correlation error: {e}"


# ---------------- Tool List ----------------
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_rainfall_data",
            "description": "Get rainfall (mm) for given states and years (exact years).",
            "parameters": {
                "type": "object",
                "properties": {
                    "states": {"type": "array", "items": {"type": "string"}},
                    "years": {"type": "array", "items": {"type": "integer"}},
                },
                "required": ["states", "years"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_top_crops",
            "description": "List top M crops by production for the given states and years (exact years only).",
            "parameters": {
                "type": "object",
                "properties": {
                    "states": {"type": "array", "items": {"type": "string"}},
                    "years": {"type": "array", "items": {"type": "integer"}},
                    "top_m": {"type": "integer"},
                },
                "required": ["states", "years", "top_m"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_total_crop_production",
            "description": "Return total crop production (sum of all crops) for the given states and years (exact years).",
            "parameters": {
                "type": "object",
                "properties": {
                    "states": {"type": "array", "items": {"type": "string"}},
                    "years": {"type": "array", "items": {"type": "integer"}},
                },
                "required": ["states", "years"],
            },
        },
    },
    # NEW correlation tool
    {
        "type": "function",
        "function": {
            "name": "get_rainfall_crop_correlation",
            "description": "Compute Pearson correlation between rainfall and total crop production for a state over the last N years.",
            "parameters": {
                "type": "object",
                "properties": {
                    "state": {"type": "string"},
                    "last_n": {"type": "integer"},
                },
                "required": ["state", "last_n"],
            },
        },
    },
]

available_functions = {
    "get_rainfall_data": get_rainfall_data,
    "get_top_crops": get_top_crops,
    "get_total_crop_production": get_total_crop_production,
    "get_rainfall_crop_correlation": get_rainfall_crop_correlation,
}


# ---------------- Conversation (multi-tool + final “Answer:” block) ----------------
def run_conversation_groq(user_question: str) -> str:
    print(f"\nUser Question: {user_question}")

    system_rules = (
        "You may call multiple different tools to answer the user's question, "
        "but never call the same function twice. "
        "- rainfall for states/years → get_rainfall_data\n"
        "- top M crops → get_top_crops (with M)\n"
        "- total/overall crop production → get_total_crop_production\n"
        "- if user asks to analyze/relate/impact/correlation → get_rainfall_crop_correlation (choose sensible last_n if not given)\n"
        "If a requested crop year has no data, still answer by showing the nearest available crop year (the tool will note it). "
        "When tools finish, produce a final natural-language answer that directly addresses the question, "
        "including comparisons like 'which is higher' if implied. Keep the source lines from tool outputs."
    )

    messages = [
        {"role": "system", "content": system_rules},
        {"role": "user", "content": user_question},
    ]

    try:
        first = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            max_tokens=2048,
            temperature=0.1,
        )
        msg = first.choices[0].message
        tool_calls = msg.tool_calls
        tool_outputs = []
        messages.append(msg)

        if tool_calls:
            seen = set()
            for call in tool_calls:
                fn_name = call.function.name
                if fn_name in seen:
                    continue
                seen.add(fn_name)
                args = parse_args(call.function.arguments) or {}

                # light defaults only if the model forgot
                if fn_name == "get_rainfall_data":
                    args.setdefault("states", ["Kerala"])
                    args.setdefault("years", [2010])
                    result = available_functions[fn_name](**args)
                elif fn_name == "get_top_crops":
                    args.setdefault("states", ["Uttar Pradesh"])
                    args.setdefault("years", [2013])
                    args.setdefault("top_m", 3)
                    result = available_functions[fn_name](**args)
                elif fn_name == "get_total_crop_production":
                    args.setdefault("states", ["Uttar Pradesh"])
                    args.setdefault("years", [2013])
                    result = available_functions[fn_name](**args)
                elif fn_name == "get_rainfall_crop_correlation":
                    args.setdefault("state", "Maharashtra")
                    args.setdefault("last_n", 10)
                    result = available_functions[fn_name](**args)
                else:
                    result = f"Unknown function: {fn_name}"

                tool_outputs.append(result)
                messages.append(
                    {
                        "tool_call_id": call.id,
                        "role": "tool",
                        "name": fn_name,
                        "content": result,
                    }
                )

            # Final NLU pass → concise conclusion from tool outputs
            final_instructions = (
                "Using ONLY the tool outputs above, answer the user's question directly. "
                "If it implies a comparison, state who is higher and the margin if visible. "
                "If correlation was requested, restate r and what it means in one line. "
                "Return a short, clear paragraph."
            )
            messages.append({"role": "system", "content": final_instructions})
            messages.append(
                {
                    "role": "user",
                    "content": f"Question: {user_question}\n\nUse the tool outputs to answer.",
                }
            )

            final = client.chat.completions.create(
                model=MODEL_NAME, messages=messages, max_tokens=300, temperature=0.0
            )
            conclusion = final.choices[0].message.content.strip()

            # Print tool outputs first, then explicit “Answer:” block
            return "\n\n".join(tool_outputs) + "\n\nAnswer:\n" + conclusion

        # If the model didn't call any tool (rare), return its text
        return msg.content.strip()

    except Exception as e:
        return f"Conversation error: {e}"


# ---------------- CLI ----------------
if __name__ == "__main__":
    print(f"--- Groq {MODEL_NAME} Chatbot Initialized ---")
    print(
        "Ask about rainfall, top crops, totals, correlation, or both. Type 'quit' to exit.\n"
    )
    while True:
        try:
            user_input = input("You: ").strip()
            if user_input.lower() in {"quit", "exit"}:
                break
            print(f"Bot:\n{run_conversation_groq(user_input)}\n")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break
