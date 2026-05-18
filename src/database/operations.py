import sqlite3
import pandas as pd
from datetime import datetime
import json

DB_PATH = "data/evaluations.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Table for evaluation tasks/scenarios
    c.execute('''
        CREATE TABLE IF NOT EXISTS scenarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_identity TEXT,
            recipient_role TEXT,
            industry_context TEXT,
            pain_points TEXT,
            created_at TIMESTAMP
        )
    ''')
    # Table for LLM generated emails and their human evaluation scores
    c.execute('''
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scenario_id INTEGER,
            model_name TEXT,
            generated_email TEXT,
            tone_score INTEGER,
            personalization_score INTEGER,
            cta_score INTEGER,
            relevance_score INTEGER,
            conciseness_score INTEGER,
            is_mock BOOLEAN,
            created_at TIMESTAMP,
            FOREIGN KEY(scenario_id) REFERENCES scenarios(id)
        )
    ''')
    conn.commit()
    conn.close()

def save_scenario(sender, role, industry, pain_points):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO scenarios (sender_identity, recipient_role, industry_context, pain_points, created_at)
        VALUES (?, ?, ?, ?, ?)
    ''', (sender, role, industry, pain_points, datetime.now().isoformat()))
    scenario_id = c.lastrowid
    conn.commit()
    conn.close()
    return scenario_id

def save_evaluation(scenario_id, model_name, generated_email, scores, is_mock=False):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO evaluations (
            scenario_id, model_name, generated_email, 
            tone_score, personalization_score, cta_score, relevance_score, conciseness_score,
            is_mock, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        scenario_id, model_name, generated_email,
        scores.get('tone', 0), scores.get('personalization', 0), scores.get('cta', 0),
        scores.get('relevance', 0), scores.get('conciseness', 0),
        is_mock, datetime.now().isoformat()
    ))
    conn.commit()
    conn.close()

def get_analytics_data():
    conn = sqlite3.connect(DB_PATH)
    query = """
        SELECT model_name, 
               AVG(tone_score) as Tone,
               AVG(personalization_score) as Personalization,
               AVG(cta_score) as CTA,
               AVG(relevance_score) as Relevance,
               AVG(conciseness_score) as Conciseness,
               COUNT(*) as evaluation_count
        FROM evaluations
        WHERE tone_score > 0
        GROUP BY model_name
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def get_scenarios():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM scenarios ORDER BY id DESC", conn)
    conn.close()
    return df
