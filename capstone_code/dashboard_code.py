import pandas as pd
import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read CSV
spacex_df = pd.read_csv("spacex_launch_dash.csv")

# Correct column names if needed
spacex_df.rename(columns={
    'Payload Mass (kg)': 'PayloadMass',
    'Launch Site': 'Launch_Site',
    'Booster Version Category': 'Booster_Version'
}, inplace=True)

max_payload = spacex_df['PayloadMass'].max()
min_payload = spacex_df['PayloadMass'].min()

# Create Dash app
app = dash.Dash(__name__)

# App layout
app.layout = html.Div(children=[
    html.H1('SpaceX Launch Records Dashboard',
            style={'textAlign': 'center', 'color': '#503D36','font-size': 40}),
    
    # Dropdown
    dcc.Dropdown(
        id='site-dropdown',
        options=[
            {'label': 'All Sites', 'value': 'ALL'},
            {'label': 'CCAFS LC-40', 'value': 'CCAFS LC-40'},
            {'label': 'VAFB SLC-4E', 'value': 'VAFB SLC-4E'},
            {'label': 'KSC LC-39A', 'value': 'KSC LC-39A'},
            {'label': 'CCAFS SLC-40', 'value': 'CCAFS SLC-40'}
        ],
        value='ALL',
        placeholder='Select a Launch Site here',
        searchable=True
    ),
    html.Br(),
    
    # Pie chart
    html.Div(dcc.Graph(id='success-pie-chart')),
    html.Br(),
    
    html.P("Payload range (Kg):"),
    # Payload slider
    dcc.RangeSlider(
        id='payload-slider',
        min=0, max=10000, step=1000,
        marks={0:'0', 2500:'2500', 5000:'5000', 7500:'7500', 10000:'10000'},
        value=[min_payload, max_payload]
    ),
    html.Br(),
    
    # Scatter chart
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])

# Callback for pie chart
@app.callback(
    Output('success-pie-chart', 'figure'),
    Input('site-dropdown', 'value')
)
def get_pie_chart(entered_site):
    if entered_site == 'ALL':
        df_counts = spacex_df[spacex_df['Class']==1].groupby('Launch_Site').size().reset_index(name='Successes')
        fig = px.pie(df_counts, values='Successes', names='Launch_Site', title='Total Success Launches By Site')
    else:
        filtered_df = spacex_df[spacex_df['Launch_Site']==entered_site]
        df_counts = filtered_df['Class'].value_counts().reset_index()
        df_counts.columns = ['Outcome','Count']
        df_counts['Outcome'] = df_counts['Outcome'].map({1:'Success', 0:'Failure'})
        fig = px.pie(df_counts, values='Count', names='Outcome', title=f'Total Success vs Failure for site {entered_site}')
    return fig

# Callback for scatter plot
@app.callback(
    Output('success-payload-scatter-chart', 'figure'),
    [Input('site-dropdown','value'),
     Input('payload-slider','value')]
)
def get_scatter_plot(entered_site, payload_range):
    low, high = payload_range
    filtered_df = spacex_df[(spacex_df['PayloadMass']>=low) & (spacex_df['PayloadMass']<=high)]
    
    if entered_site == 'ALL':
        fig = px.scatter(
            filtered_df, x='PayloadMass', y='Class',
            color='Booster_Version', hover_data=['Launch_Site'],
            title='Payload vs Success for All Sites'
        )
    else:
        site_df = filtered_df[filtered_df['Launch_Site']==entered_site]
        fig = px.scatter(
            site_df, x='PayloadMass', y='Class',
            color='Booster_Version', hover_data=['Launch_Site'],
            title=f'Payload vs Success for site {entered_site}'
        )
    return fig

# Run the app
if __name__ == '__main__':
    app.run_server(debug=True)