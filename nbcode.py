import ipywidgets as widgets
from requests import get
from tqdm.notebook import tqdm
from IPython.display import display, clear_output


#  Global Variable Definitions to enable data to 
#  be accessible from the notebooks scope from 
#  IPyWidget Inputs - no straightforward variable return
#  from forms

indications = []
global form_result
sections = {"fields": ""}




# API Query Functions
# Both for Clinical Trial Metadata, API Endpoint Validation
# And for Actual Study Data

def check_api():
    x = "https://clinicaltrials.gov/api/v2"
    print(f"This notebook will use the API endpoint {x}")
    user = input("If this is correct press <Enter>, otherwise enter a new endpoint URL:")
    if user != "": apiurl = user
    else: apiurl = x
    try:version = get(apiurl+"/version").json().get("apiVersion")
    except Exception as error: print("The API is not accessible: ", error)
    finally:  
        print(f"\nThe Current API Version is {version}")
        if version != "2.0.5":
            print("This code was designed for use with API Version 2.0.1 and may not function correctly")
    return(apiurl)

def query_metadata_api(x):
    def extract_fields(node, path=""):
        fields = []
        current_path = f"{path}.{node['name']}" if path else node['name']
        if 'children' in node:
            for child in node['children']:
                fields.extend(extract_fields(child, current_path))
        else:
            fields.append(current_path)
        return fields
    response = get(x)
    response.raise_for_status() 
    metadata = response.json()
    all_fields = []
    for section in metadata:
        all_fields.extend(extract_fields(section))
    return all_fields

def query_api(params,queryurl):
    all_studies = []
    with tqdm(desc="Fetching pages", unit="page") as pbar:
        while True:
            response = get(queryurl, params=params)
            if response.status_code != 200:
                print("Error:", response.status_code)
                print("Response:", response.text)
                break
            data = response.json()
            studies = data.get("studies", [])
            all_studies.extend(studies)
            next_token = data.get("nextPageToken")
            if not next_token: break
            params["pageToken"] = next_token
        return all_studies


# General Text processing and data-return
# functions, defined here to keep the notebook
# tidy of excess code

def build_query(x):
    startdate,enddate,indications = x
    queryterm = " OR ".join(indications)
    queryterm = "(" + queryterm + ")"
    queryterm += f" AND AREA[StartDate]RANGE[{startdate},{enddate}]"
    return queryterm

def get_form_result():
    return form_result

    
# IPython Widget Forms are Defined Here
# CallBack Functions, Widget Definition
# And Display Functions

# CALLBACK FUNCTIONS
def add_indication(x):
    with indications_text_output:
        if indications_text_input.value.strip():
            indications.append(indications_text_input.value.strip())
            print(f"Added: {indications_text_input.value.strip()}")
            indications_text_input.value = ''

def finish_input(x):
    global form_result
    with final_output:
        clear_output()
        startdate, enddate = start_date_selector.value, end_date_selector.value
        if startdate and enddate and indications:
            print(f"\n\nStart Date: {startdate}")
            print(f"End Date: {enddate}")
            print(f"Indications: {indications}")
            form_result = (startdate,enddate,indications)


# INDICATION AND DATE SELECTOR FORM
# DOESNT WORK WITHOUT DEFINITION OF
# WIDGETS IN NBCODE.PY SCOPE

start_date_selector = widgets.DatePicker( description='Pick a Start Date',disabled=False)
end_date_selector = widgets.DatePicker( description='Pick an End Date',disabled=False)
indications_text_input = widgets.Text(description='Indication:')
indications_text_output, final_output = widgets.Output(), widgets.Output()
add_indication_button = widgets.Button(description='Add Word', button_style='primary')
add_indication_button.on_click(add_indication)
submit = widgets.Button(description="Submit")
submit.on_click(finish_input)


def selector_form():
    #widget display
    display(widgets.HBox([start_date_selector, end_date_selector]))
    display(widgets.HBox([indications_text_input, add_indication_button]))
    display(indications_text_output)
    display(final_output)
    display(submit)



# METADATA FIELDS SELECTOR FORM
def fields_selector(field_list):
    global sections
    checkboxes = [widgets.Checkbox(value=False, description=field, layout=widgets.Layout(width='600px')) for field in field_list]
    checkbox_layout = widgets.VBox(checkboxes)
    submit_button = widgets.Button(description="Generate Query")
    output = widgets.Output()

    def on_submit_clicked(b):
        global sections
        selected_fields = [cb.description for cb in checkboxes if cb.value]
        sections["fields"] = ",".join(selected_fields)
        with output:
            output.clear_output()
            print("Selected Fields:")
            print(sections["fields"])
            
    submit_button.on_click(on_submit_clicked)
    display(checkbox_layout, submit_button, output)



    
