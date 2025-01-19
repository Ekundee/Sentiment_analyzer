# from dash import Dash, html, dcc, callback, Output, dash_table, State, Input
# import base64
# import io
# import pandas as pd
# import plotly.express as px
# import joblib
# from sklearn.feature_extraction.text import TfidfVectorizer
# import math
# import numpy as np
# from sklearn.preprocessing import StandardScaler


# # Load the pre-trained SVM model
# svm_model = joblib.load("model/svm_classifier_with_age_feature.joblib")
# vectorizer = joblib.load("vectorizer/vectorizer_with_age_feature.joblib")

# app = Dash(__name__)

# app.layout = html.Div(
#     children=[
#         html.H1("Movie Review Analyser"),

#         dcc.Upload(
#             id="fileUpload",
#             children=html.Button("Upload CSV File"),
#             multiple=False,
#             style={"marginBottom": "20px", "padding": "10px", "border": "1px solid black"}
#         ),

#         html.Div(id="plotsContainer", style={"marginTop": "20px"}),
#     ]
# )

# # Helper function to parse the uploaded file
# def parse_contents(contents, filename):
#     content_type, content_string = contents.split(',')

#     # print(content_string, content_type)
#     decoded = base64.b64decode(content_string)

#     try:
#         if 'csv' in filename:
#             # Assume that the user uploaded a CSV file
#             df = pd.read_csv(io.StringIO(decoded.decode('utf-8')))
#         else:
#             return None, "File format not supported. Please upload a CSV file."
#     except Exception as e:
#         return None, f"Error processing file: {str(e)}"

#     return df, None

# @callback(
#     Output('plotsContainer', 'children'),
#     [Input('fileUpload', 'contents')],
#     [State('fileUpload', 'filename')]
# )
# def update_output(contents, filename):
#     if contents is None:
#         return px.histogram(title="No data available")

#     # Parse the file
#     df, error = parse_contents(contents, filename)
#     if error:
#         return px.histogram(title=error)

#     # Check for required columns
#     if 'text' not in df.columns or 'age' not in df.columns:
#     # if 'review' not in df.columns or 'age' not in df.columns:
#         return px.histogram(title="Error: The file must contain 'review' and 'age' columns.")

#     # df["age"] = pd.to_numeric(df["age"])
#     # Histogram for age
#     age_histogram = px.histogram(df, x="age", title="Age Distribution", nbins=math.ceil(math.sqrt(len(df))))
#     age_histogram.update_traces(marker_line_width=1.5, marker_line_color="black") 
   

#     x_values = vectorizer.transform(df['text'])
#     x_values = np.array(x_values.todense())

#     scalar = StandardScaler()
#     df['scaled_age'] = scalar.fit_transform(df[['age']])
#     scaled_age_column = df['scaled_age'].values.reshape(-1, 1)
#     x_values = np.hstack((x_values, scaled_age_column))
#     y_values = svm_model.predict(x_values)
#     y_category = ['Positive' if i == 2  else 'Negative' for i in y_values]


#     polarityDf = pd.DataFrame({
#         'category': [i for i in y_category],
#         'polarity': [i for i in y_values],
#     })
#     print(polarityDf)

#     review_barchart = px.bar(polarityDf, x="polarity", title="Review Count Distribution", color="polarity")
#     # Sample DataFrame
#     df1 = pd.DataFrame({
#         "Category": ["A", "B", "C"],
#         "Values": [10, 15, 20],
#         # "Colors": ["red", "blue", "green"]
#     })

#     # print([10, 15, 20].shape)


#     # Bar Chart
#     # review_barchart = px.bar(df1, x="Category", y="Values")
#     polarity_piechart = px.pie(polarityDf, names='category', values='polarity', title="Polarity Distribution")

#     return [
#         dcc.Graph(figure=age_histogram, className="plotContainer"),
#         dcc.Graph(figure=review_barchart, className="plotContainer"),
#         dcc.Graph(figure=polarity_piechart, className="plotContainer")
#     ]

# if __name__ == "__main__":
#     app.run_server(debug=True)



from dash import Dash, html, dcc, callback, Output, dash_table, State, Input, no_update
import base64
import io
import pandas as pd
import plotly.express as px
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
import math
import numpy as np
from sklearn.preprocessing import StandardScaler
import dash_bootstrap_components as dbc
import time
from dash.exceptions import PreventUpdate
import plotly.graph_objects as go

# html.H1("Movie Review Analyser"),

#         dcc.Upload(
#             id="fileUpload",
#             children=html.Button("Upload CSV File"),
#             multiple=False,
#             style={"marginBottom": "20px", "padding": "10px", "border": "1px solid black"}
#         ),

#         html.Div(id="plotsContainer", style={"marginTop": "20px"}),

# Load the pre-trained SVM model
svm_model = joblib.load("./model/svm_classifier_with_age_feature.joblib")
vectorizer = joblib.load("./vectorizer/vectorizer_with_age_feature.joblib")

# c = px.histogram(pd.read_csv("./train_dataset.csv"))
# c.update_layout(
#     # width=500,  # Adjust this to control the width
#     # height=400, # Optional: adjust height as well
#      margin=dict(
#         l=10,  # Left margin
#         r=10,  # Right margin
#         t=30,  # Top margin
#         b=30   # Bottom margin
#     )
# )

app = Dash(__name__)

app.layout = html.Div(
    className="body",
    children=[
        html.Div(
            className="container",
            children=[
                html.Div(
                    className="header",
                    children=[
                        html.P("MOVIE REVIEW ANALYZER")
                    ],
                ),
                html.Div(
                    className="main",
                    children=[

                        # This is the first section where user uploads the dataset
                        html.Div(
                            className="section1",
                            children=[
                                dcc.Upload(
                                    id="fileUpload",
                                    children=[
                                        html.Div([
                                            'Drag and Drop or ',
                                            html.A('Select Files')
                                        ])
                                    ],
                                    multiple=False,
                                    className="uploadDiv",
                                ),
                                html.Div(id="fileName")
                            ],
                        ),
                       
                        # This is the second section where the user drops certain criteria
                        html.Div(
                            id="section2",
                            className="section2",
                            children=[
                                # html.Div(
                                #     id="ageFeatureChoiceDiv",
                                #     className="dropdownDiv",
                                #     children=[
                                #         html.P(children="Do you have the age feature?"),
                                #         dcc.Dropdown(
                                #             id="ageFeatureChoice",
                                #             className="dropdown",
                                #             options=[
                                #                 {"label": "Yes", "value": "yes"},
                                #                 {"label": "No", "value": "no"},
                                #             ],
                                #             style={"width": "100%"}
                                #         )
                                #     ],
                                # ),
                                html.Div(
                                    id="reviewColumnChoiceDiv",
                                    className="dropdownDiv",
                                    children=[
                                        html.P(children="Select the review column"),
                                        dcc.Dropdown(
                                            id="reviewColumnChoice",
                                            className="dropdown",
                                            style={"width": "100%"}
                                        )
                                    ],
                                ),
                                html.Div(
                                    id="ageColumnChoiceDiv",
                                    className="dropdownDiv",
                                    children=[
                                        html.P(children="Select the age column"),
                                        dcc.Dropdown(
                                            id="ageColumnChoice",
                                            className="dropdown",
                                            style={"width": "100%"}
                                        )
                                    ],
                                ),
                            ],
                        ),

                        html.Div(
                            className="section3",
                            id="section3",
                            children=[html.Button("Analyse", id="analyseButton",className="button")],
                        ),

                        html.Div(
                            className="section4",
                            id="section4",
                        ),

                        
                    ],
                ),
            ],
        )
    ]
)

# @callback(Output('', 'children', allow_duplicate=True), [Input('fileUpload', 'contents')], prevent_initial_call=True)
# def input_triggers_spinner(value):
#     time.sleep(1)
#     raise PreventUpdate


@callback(
        Output('section4', 'children', allow_duplicate=True), 
        [
            Input('analyseButton', 'n_clicks'), 
            Input('ageColumnChoice', 'value'), 
            Input('reviewColumnChoice', 'value'),
            Input('fileUpload', 'contents')
        ],
        [State('fileUpload', 'filename')],
        prevent_initial_call=True
)
def analyseData(isButtonClicked, ageColumnChoice, reviewColumnChoice, contents, filename):
    if not isButtonClicked:
        raise PreventUpdate
    
    if contents is None:
        return px.histogram(title="No data available")

    # Parse the file
    df, error = parse_contents(contents, filename)
    if error:
        return px.histogram(title=error)

    # Check for required columns
    if ageColumnChoice not in df.columns or reviewColumnChoice not in df.columns:
        return px.histogram(title="Error: The file must contain 'review' and 'age' columns.")

    # Histogram for age
    age_histogram = px.histogram(df, x=ageColumnChoice, title="Age Distribution", nbins=math.ceil(math.sqrt(len(df))))
    age_histogram.update_traces(marker_line_width=1.5, marker_line_color="black") 
   

    x_values = vectorizer.transform(df[reviewColumnChoice])
    x_values = np.array(x_values.todense())

    scalar = StandardScaler()
    df['scaled_age'] = scalar.fit_transform(df[['age']])
    scaled_age_column = df['scaled_age'].values.reshape(-1, 1)
    x_values = np.hstack((x_values, scaled_age_column))
    y_values = svm_model.predict(x_values)
    y_category = ['Positive' if i == 2  else 'Negative' for i in y_values]


    polarityDf = pd.DataFrame({
        'category': y_category,
        'polarity': y_category,
    })


    polarityDf.to_csv("ytm.csv")
    print(polarityDf.describe())
    # review_barchart = px.bar(polarityDf, x="polarity",  title="Review Count Distribution", color="category")
    # polarity_piechart = px.pie(polarityDf, names='category', values='category', title="Polarity Distribution")
    # polarity_summary = polarityDf.groupby('category')['polarity'].sum().reset_index()
    polarity_summary = polarityDf.groupby('category').size().reset_index(name='polarity')

    # Step 2: Create the pie chart figure
    polarity_piechart = px.pie(
        polarity_summary,
        names='category',
        values='polarity',
        title="Polarity Distribution"
    )

    review_barchart = px.bar(
        polarity_summary,
        x='category',  # Use 'x' instead of 'names' for bar charts
        y='polarity',  # Use 'y' instead of 'values' for bar charts
        title="Polarity Distribution"
    )
    print(polarity_summary)


    age_histogram.update_layout(margin=dict(l=40, r=40, t=40, b=40 ))
    polarity_piechart.update_layout(margin=dict(l=40, r=40, t=40, b=40 ))
    return [
        dcc.Graph(figure=age_histogram, className="plotContainer"),
        # dcc.Graph( figure={
        #     'data': [
        #         {'x': polarity_summary['category'], 'y': polarity_summary['polarity'], 'type': 'bar', 'name': 'SF'},
        #     ],
        #     'layout': {
        #         'title': 'Dash Data Visualization'
        #     }
        # }),
        dcc.Graph(figure=review_barchart, className="plotContainer"),
        dcc.Graph(figure=polarity_piechart, className="plotContainer")
    ]
    


# Helper function to parse the uploaded file
def parse_contents(contents, filename):
    _, content_string = contents.split(',')
    # print(content_string, content_type)
    decoded = base64.b64decode(content_string)
    try:
        if 'csv' in filename:
            # Assume that the user uploaded a CSV file
            df = pd.read_csv(io.StringIO(decoded.decode('utf-8')))
        else:
            return None, "File format not supported. Please upload a CSV file."
    except Exception as e:
        return None, f"Error processing file: {str(e)}"

    return df, None

@callback(
    Output('fileName', "style"),
    Output('section2', "style", allow_duplicate = True),
    Output('fileName', "children"),
    Output('reviewColumnChoice', "options"),
    Output('ageColumnChoice', "options"),
    # Output('plotsContainer', 'children'),
    [Input('fileUpload', 'contents')],
    [State('fileUpload', 'filename')],
    prevent_initial_call=True 
)
def update_output(contents, filename):
    if contents is None:
        return px.histogram(title="No data available")

    # Parse the file
    df, error = parse_contents(contents, filename)
    if error:
        return px.histogram(title=error)

    # Check for required columns
    if 'text' not in df.columns or 'age' not in df.columns:
    # if 'review' not in df.columns or 'age' not in df.columns:
        return px.histogram(title="Error: The file must contain 'review' and 'age' columns.")

    # df["age"] = pd.to_numeric(df["age"])
    # Histogram for age
    age_histogram = px.histogram(df, x="age", title="Age Distribution", nbins=math.ceil(math.sqrt(len(df))))
    age_histogram.update_traces(marker_line_width=1.5, marker_line_color="black") 
   

    x_values = vectorizer.transform(df['text'])
    x_values = np.array(x_values.todense())

    scalar = StandardScaler()
    df['scaled_age'] = scalar.fit_transform(df[['age']])
    scaled_age_column = df['scaled_age'].values.reshape(-1, 1)
    x_values = np.hstack((x_values, scaled_age_column))
    y_values = svm_model.predict(x_values)
    y_category = ['Positive' if i == 2  else 'Negative' for i in y_values]


    polarityDf = pd.DataFrame({
        'category': [i for i in y_category],
        'polarity': [i for i in y_values],
    })
    print(polarityDf)

    review_barchart = px.bar(polarityDf, x="polarity", title="Review Count Distribution", color="polarity")
    polarity_piechart = px.pie(polarityDf, names='category', values='polarity', title="Polarity Distribution")

    polarity_piechart.update_layout(
        width=900,  # Adjust this to control the width
        height=900  # Optional: adjust height as well
    )
    # return [
    #     filename,
    #     # dcc.Graph(figure=age_histogram, className="plotContainer"),
    #     # dcc.Graph(figure=review_barchart, className="plotContainer"),
    #     # dcc.Graph(figure=polarity_piechart, className="plotContainer")
    # ]
    print(filename)

    tableColumnOptions = [{"label" : str.title(i), "value": i} for i in df.columns]

    return {"display": "flex"}, {"display": "grid"}, [filename], tableColumnOptions, tableColumnOptions



# @callback(
#     Output('section2', "style", allow_duplicate = True),
#     # Output('plotsContainer', 'children'),
#     Input('ageFeatureChoice', 'value'),
#     prevent_initial_call=True 
# )
# def ageFeatureChoice(value):
#     print(value)
#     return {""}
if __name__ == "__main__":
    app.run_server(debug=True)
