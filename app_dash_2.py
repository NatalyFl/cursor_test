import dash
from dash import dcc, html
from dash.dependencies import Input, Output, State
import pandas as pd
import plotly.express as px
import numpy as np

# Load the dataframe
try:
    df = pd.read_csv('your_data.csv', parse_dates=True)
except FileNotFoundError:
    raise Exception("The file 'your_data.csv' was not found. Ensure it is in the same directory as this script.")
columns = df.columns

app = dash.Dash(__name__, suppress_callback_exceptions=True)

# Initialize a dictionary to store the category of each column
categories_dict = {col: None for col in columns}

def init_categories():
    # Update the dictionary with default values for each column
    for col in columns:
        if np.issubdtype(df[col].dtype, np.number):
            categories_dict[col] = 'driver'
        elif np.issubdtype(df[col].dtype, np.datetime64):
            categories_dict[col] = 'time'
        else:
            categories_dict[col] = 'hierarchy'

def render_page_1():
    return html.Div([
        html.H1('Assign Categories to Columns', style={"textAlign": "center", "color": "#2c3e50", "marginBottom": "30px"}),
        html.Div([
            html.Div([
                html.Label(col, style={"fontWeight": "bold", "marginRight": "10px"}),
                dcc.Dropdown(
                    options=[
                        {'label': 'Time', 'value': 'time'},
                        {'label': 'Hierarchy', 'value': 'hierarchy'},
                        {'label': 'Driver', 'value': 'driver'},
                        {'label': 'Target', 'value': 'target'},
                        {'label': 'Others', 'value': 'others'}
                    ],
                    id=f'category-select-{col}',
                    value=categories_dict[col],
                    placeholder='Select a category',
                    style={"width": "250px"}
                )
            ], style={"display": "flex", "alignItems": "center", "marginBottom": "15px"})
            for col in columns
        ], style={"maxWidth": "500px", "margin": "auto"}),
        html.Button('Submit', id='submit-categories', n_clicks=0, style={"marginTop": "30px", "width": "150px", "backgroundColor": "#2980b9", "color": "white", "fontWeight": "bold", "borderRadius": "8px", "border": "none", "padding": "10px"})
    ], style={"backgroundColor": "#f7f7f7", "padding": "40px", "borderRadius": "12px", "boxShadow": "0 2px 8px #ccc", "maxWidth": "600px", "margin": "40px auto"})

def render_page_2(categories_dict):
    target_col = next((col for col, cat in categories_dict.items() if cat == 'target'), None)
    driver_cols = [col for col, cat in categories_dict.items() if cat == 'driver']
    hierarchy_cols = [col for col, cat in categories_dict.items() if cat == 'hierarchy']
    time_cols = [col for col, cat in categories_dict.items() if cat == 'time']

    if not target_col or not driver_cols or not time_cols:
        return html.Div([
            html.H1('Please select at least one target, one driver, and one time column'),
            html.A('Return to the first page', href='/')
        ])

    # Use the first time column for plotting; adjust as needed
    time_col = time_cols[0]

    return html.Div([
        html.H1('Target and Driver Graphs', style={"textAlign": "center", "color": "#2c3e50", "marginBottom": "30px"}),
        html.Div([
            # Left side: dropdowns
            html.Div([
                html.Label('Filter by Hierarchy', style={"fontWeight": "bold", "fontSize": "18px", "marginBottom": "10px"}),
                *[
                    html.Div([
                        html.Label(f'Select {col} Level', style={"marginRight": "10px", "fontWeight": "bold"}),
                        dcc.Dropdown(
                            options=[{'label': str(val), 'value': val} for val in df[col].unique()],
                            id={'type': 'hierarchy-level-select', 'column': col},
                            placeholder=f'Select {col} level',
                            style={"width": "220px"}
                        )
                    ], style={"display": "flex", "alignItems": "center", "marginBottom": "12px"})
                    for col in hierarchy_cols
                ],
                html.Label('Select Driver', style={"fontWeight": "bold", "fontSize": "16px", "marginBottom": "10px", "marginTop": "30px"}),
                dcc.Dropdown(
                    options=[{'label': drv, 'value': drv} for drv in driver_cols],
                    id='driver-select',
                    placeholder='Select a driver to display',
                    style={"width": "220px", "marginBottom": "20px"}
                ),
            ], style={"backgroundColor": "#eaf6fb", "padding": "20px", "borderRadius": "8px", "boxShadow": "0 1px 4px #ddd", "minWidth": "270px", "maxWidth": "300px", "marginRight": "40px"}),
            # Right side: charts stacked vertically
            html.Div([
                dcc.Graph(id='target-graph', style={"height": "350px", "marginBottom": "30px", "boxShadow": "0 1px 4px #ddd", "backgroundColor": "#fff", "borderRadius": "8px"}),
                dcc.Graph(id='driver-graph', style={"height": "350px", "boxShadow": "0 1px 4px #ddd", "backgroundColor": "#fff", "borderRadius": "8px"})
            ], style={"flex": "1", "display": "flex", "flexDirection": "column", "justifyContent": "center"})
        ], style={"display": "flex", "flexDirection": "row", "alignItems": "flex-start", "maxWidth": "1200px", "margin": "auto"})
    ], style={"backgroundColor": "#f7f7f7", "padding": "40px", "borderRadius": "12px", "boxShadow": "0 2px 8px #ccc", "maxWidth": "1200px", "margin": "40px auto"})

# Initialize categories dict with default values
init_categories()

app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    dcc.Store(id='categories-store', data=categories_dict),
    html.Div(id='page-content', children=render_page_1())
])

@app.callback(
    [Output('page-content', 'children'),
     Output('url', 'pathname'),
     Output('categories-store', 'data')],
    Input('submit-categories', 'n_clicks'),
    [State(f'category-select-{col}', 'value') for col in columns]
)
def display_page(n_clicks, *values):
    # Update dictionary with user-selected values
    categories_dict = {col: val for col, val in zip(columns, values)}

    # Format the column(s) chosen as 'time' to datetime
    for col, cat in categories_dict.items():
        if cat == 'time':
            try:
                df[col] = pd.to_datetime(df[col],format='%d-%m-%y', errors='coerce')
            except Exception as e:
                print(f"Could not convert column '{col}' to datetime: {e}")

    if n_clicks is None or n_clicks == 0:
        return render_page_1(), '/', categories_dict
    else:
        return render_page_2(categories_dict), '/page-2', categories_dict
    

from dash.dependencies import ALL

@app.callback(
    [Output('target-graph', 'figure'),
     Output('driver-graph', 'figure')],
    Input('driver-select', 'value'),
    Input({'type': 'hierarchy-level-select', 'column': ALL}, 'value'),
    State('categories-store', 'data')
)
def update_graphs(selected_driver, selected_levels, categories_dict):
    hierarchy_cols = [col for col, cat in categories_dict.items() if cat == 'hierarchy']
    time_cols = [col for col, cat in categories_dict.items() if cat == 'time']
    target_col = next((col for col, cat in categories_dict.items() if cat == 'target'), None)

    # Use the first time column for plotting; adjust as needed
    time_col = time_cols[0] if time_cols else None

    # Apply hierarchy level filters
    filtered_df = df
    for col, level in zip(hierarchy_cols, selected_levels):
        if level:
            filtered_df = filtered_df[filtered_df[col] == level]

    if selected_driver and target_col:
        target_figure = px.line(filtered_df, x=time_col, y=target_col, title='Target Variable over Time')
        driver_figure = px.line(filtered_df, x=time_col, y=selected_driver, title=f'Driver: {selected_driver} over Time')
        return target_figure, driver_figure

    return {}, {}


if __name__ == '__main__':
    app.run(debug=True)