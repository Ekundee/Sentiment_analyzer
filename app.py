from dash import Dash, html, dcc, callback, Output, dash_table, State, Input
import base64
import datetime
import io
import pandas as pd


app = Dash(__name__)

app.layout = html.Div(
    children= [
        html.H1("Movie review analyser"),

        html.Div(
            children=[
                html.P(children=["Does your data have the age feature?"]),
                dcc.RadioItems(
                    id="fileTypeSelector",
                    options=[
                        {'label': 'Yes', 'value': 'yes'},
                        {'label': 'No', 'value': 'no'}
                    ],
                    value="yes",
                    inline=True,
                    style={"gap": "10px", "display": "flex"}
                )
            ]
        ),

        html.P(id="choice"),

        dcc.Upload(
            id="fileUpload",
            children='Upload review file',
            className='uploadDiv'
        ),

        html.Div(id="output-data-upload")

    ]
)

@callback(Output('choice', 'children'),
          Input('fileTypeSelector', 'value'))
def call(fileType):
      print(fileType)
      return "l"

def parse_contents(contents, filename, date):
    content_type, content_string = contents.split(',')

    decoded = base64.b64decode(content_string)
    try:
        if 'csv' in filename:
            # Assume that the user uploaded a CSV file
            df = pd.read_csv(
                io.StringIO(decoded.decode('utf-8')))
        elif 'xls' in filename:
            # Assume that the user uploaded an excel file
            df = pd.read_excel(io.BytesIO(decoded))
    except Exception as e:
        print(e)
        return html.Div([
            'There was an error processing this file.'
        ])

    return html.Div([
        html.H5(filename),
        html.H6(datetime.datetime.fromtimestamp(date)),

        dash_table.DataTable(
            df.to_dict('records'),
            [{'name': i, 'id': i} for i in df.columns]
        ),

        html.Hr(),  # horizontal line

        # For debugging, display the raw contents provided by the web browser
        html.Div('Raw Content'),
        html.Pre(contents[0:200] + '...', style={
            'whiteSpace': 'pre-wrap',
            'wordBreak': 'break-all'
        })
    ])

@callback(Output('output-data-upload', 'children'),
              Input('fileUpload', 'contents'),
              State('fileUpload', 'filename'),
              State('fileUpload', 'last_modified'))
def update_output(list_of_contents, list_of_names, list_of_dates):
    if list_of_contents is not None:
        children = [
            parse_contents(c, n, d) for c, n, d in
            zip(list_of_contents, list_of_names, list_of_dates)]
        return children

if __name__ == "__main__":
    app.run_server(debug=True)