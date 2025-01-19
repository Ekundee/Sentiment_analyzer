import pandas as pd
import plotly.express as px

df = pd.read_csv("test.csv")
age_histogram = px.histogram(df, x="age", title="Age Distribution", nbins=len(df))
age_histogram.show()