import pandas as pd
import dash
from dash import html, dcc
from dash.dependencies import Input, Output, State
import plotly.graph_objects as go
import plotly.express as px
from dash import no_update
import datetime as dt
import wget

#Create app
app = dash.Dash(__name__)

# Clear the layout and do not display exception till callback gets executed
app.config.suppress_callback_exceptions = True

#df =  pd.read_csv(r"Falcon9_Launch_dataset_labeled.csv")


df = pd.read_csv("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_1.csv")
df['Outcome'].unique()
df['Outcome_Class'] = False
df['Outcome_Class'] = ( (df['Outcome'] == "True ASDS") | (df['Outcome'] == "True Ocean") | (df['Outcome'] == "True RTLS")  ) 




launch_sites = df['LaunchSite'].unique().tolist()
launch_sites = ["All"] + launch_sites

selected_launchs_site = "All"

#select payload mass range
min_payload = df['PayloadMass'].min()
max_payload = df['PayloadMass'].max()



#Layout Section of Dash

app.layout = html.Div(children=[
    
    html.H1("SPACE X LAUNCH DATA", style={'textAlign': 'center', 'color': "#A31D1D", 'font-size': 50}),

    # Outer division starts
    html.Div([
        # First inner division for dropdown helper text and controls
        html.Div([
            html.H2("Select A Launch Site :", style={'textAlign': 'left', 'color': "#1A2756", 'font-size': 30}),
            dcc.Dropdown(
                options=launch_sites,
                value='All',
                id='location-dropdown'
            ),
            html.Div([dcc.Graph(id='pie-chart')], id='graph-1'),
        ]),

        # Second inner division for output graphs
        html.Div([
            # Dropdown to select year
            html.H2('Set Payload Mass (Kg) Range:', style={'textAlign': 'left', 'color': "#1A2756", 'font-size': 30}),
            dcc.RangeSlider(id='range-slider', min=0, max=max_payload, step=round(max_payload/20), value=[0, max_payload]),
            html.Div([dcc.Graph(id='scatter-chart')], id='graph-2')])
    ])
])

#layout ends



# Callback 1: update slider range + pie chart when dropdown changes
@app.callback(
    Output(component_id='range-slider', component_property='min'),
    Output(component_id='range-slider', component_property='max'),
    Output(component_id='range-slider', component_property='value'),
    Output(component_id='pie-chart', component_property='figure'),
    Input(component_id='location-dropdown', component_property='value')
)


def update_slider_and_pie(launch_site):
    
    # Filter data
    if(launch_site == "All"):
        df1 = df      
    else:
        df1 = df[df['LaunchSite'] == launch_site]
    
    payload_min, payload_max = df1['PayloadMass'].min(), df1["PayloadMass"].max()

    #pld_stp = round((max_payload-payload_min)/20)

    pld_val = [payload_min,payload_max]

    counts = df1['Outcome_Class'].value_counts().reset_index()
    counts.columns = ['Outcome_Class', 'Count']
    label_map = {True: "Success", False: "Failure"}
    counts['Outcome_Label'] = counts['Outcome_Class'].map(label_map)

    pie_fig = px.pie(
    counts,
    names='Outcome_Label',
    values='Count',
    color='Outcome_Label',
    color_discrete_map={"Success": "blue", "Failure": "orange"},
    title=f"Percentage of Success and Failure at Site {launch_site}")


    return payload_min, payload_max, pld_val, pie_fig


# Callback 2: update scatter chart when slider changes
@app.callback(
    Output(component_id='scatter-chart', component_property='figure'),
    Input(component_id='location-dropdown', component_property='value'),
    Input(component_id='range-slider', component_property='value')
)

def update_scatter(launch_site, pld_range):

    if(launch_site == "All"):
        df1 = df      
    else:
        df1 = df[df['LaunchSite'] == launch_site]

    df1 = df1[(df['PayloadMass'] >= pld_range[0]) & (df1['PayloadMass'] <= pld_range[1])]

    label_map = {True: "Success", False: "Failure"}
    df1['Outcome_Label'] = df1['Outcome_Class'].map(label_map)

    scatter_fig = px.scatter(
        df1, x='PayloadMass', y="Outcome_Class",
        color='Outcome_Label',
        labels='Outcome_Label',
        title=f"Payload Mass vs Success Outcome ({launch_site})"
    )
    return scatter_fig


if __name__ == '__main__':
    app.run(debug=True)    
    #app.run_server(debug=True)
