from contextlib import closing
from pathlib import Path
import sqlite3

import pandas as pd
import streamlit as st

from expense_import import COLUMNS, parse_upload

DB_PATH = Path(__file__).with_name("data.db")