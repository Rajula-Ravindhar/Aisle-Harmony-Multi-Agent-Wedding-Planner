from langchain.agents import create_agent,AgentState
from langchain.tools import tool,ToolRuntime
from langchain.messages import HumanMessage,ToolMessage
from langgraph.types import Command
from langgraph.checkpoint.memory import InMemorySaver
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from tavily import TavilyClient
import os
from serpapi import GoogleSearch
from langsmith import Client
from langchain_core.tracers import LangChainTracer
from pydantic import BaseModel, Field
from typing import List
from dotenv import load_dotenv

load_dotenv()

#---------------------------------------------------
# state schema
#----------------------------------------------------
class Input_schema(AgentState):  #agent state
    source : str
    destination : str
    start_date : str
    end_date :str
    music_genre : str
    guests : str


class FinalPlan(BaseModel):
    venues: List[str] = Field(description="List of wedding venues, capacity, and price & details.")
    music: List[str] = Field(description="List of music tracks : artists.")
    flights: List[str] = Field(description="List of flight details, sources, and destinations.")


#---------------------------------------------------
# models
#----------------------------------------------------
# models :

#1
api_key1 = os.getenv('fast_model1')
model1  = ChatGroq(model = 'llama-3.1-8b-instant',api_key = api_key1,temperature=0)

#2
api_key2 = os.getenv('fast_model2')
model2 = ChatGroq(model = 'llama-3.1-8b-instant',api_key = api_key2,temperature=0)

#3
api_key3 = os.getenv('fast_model3')
model3 = ChatGroq(model = 'llama-3.1-8b-instant',api_key = api_key3,temperature=0)


#---------------------------------------------------
# sub agent tools
#----------------------------------------------------

# Venue tool
Tavily_api_key = os.getenv('tavily_apikey')
tavily_client = TavilyClient(api_key = Tavily_api_key)

@tool
def Venue_search(query:str):
    """Search the wedding venues in web """
    response1 = tavily_client.search(query)
    return response1


# music tool
@tool
def Music_search(genre: str):
    """Searches the internet for top 5 music tracks in a specific genre."""
    
    # Force Tavily to look for simple, straightforward lists
    query = f"top 5 most popular {genre} songs for a wedding playlist"
    
    try:
        # Using the same tavily_client you use for the venue agent
        response = tavily_client.search(query=query, search_depth="basic")
        
        # We extract just the text content from the top 3 web results
        web_snippets = [result['content'] for result in response.get('results', [])[:3]]
        
        # Join it into one simple text block for the LLM to read
        clean_text = "\n".join(web_snippets)
        
        print(f"--- DEBUG: Web Data Pulled -> {clean_text[:50]}... ---")
        return clean_text
        
    except Exception as e:
        return f"Web Search Error: {e}"
    
# flight tool 
@tool
def flight_tools(source: str, destination: str, start_date: str, end_date: str):
    """Retrieves structured flight data using Google Flights."""
    params = {
        "engine": "google_flights",
        "departure_id": source, 
        "arrival_id": destination,
        "outbound_date": start_date, 
        "return_date": end_date,
        "currency": "INR",
        "api_key": os.getenv('google_flights')
    }

    try:
        search = GoogleSearch(params)
        results = search.get_dict()
        
        # Target the 'best_flights' key seen in your debug log
        best_flights = results.get("best_flights", [])
        
        if not best_flights:
            return "No flights found for these dates."

        summary = "Top Flight Options:\n"
        for f in best_flights[:3]: # Take top 3
            price = f.get('price')
            # Extract airline from the first segment of the flight
            airline = f.get('flights', [{}])[0].get('airline', 'Unknown Airline')
            dep_time = f.get('flights', [{}])[0].get('departure_airport', {}).get('time', 'N/A')
            summary += f"- {airline}: ₹{price} (Departure: {dep_time})\n"
            
        print(f"--- TOOL SUCCESS: Flight Summary Created ---\n{summary}")
        return summary
    except Exception as e:
        return f"Flight Tool Error: {e}"


#---------------------------------------------------
# sub agents
#----------------------------------------------------
Flight_Agent = create_agent(
    model = model2,
    tools = [flight_tools],
    system_prompt= """
    You are a Flight Search Agent. Use your tools to find cheap flights.
    CRITICAL INSTRUCTION: You must NOT return raw JSON. 
    You must read the search results and extract the top 3 best flights.
    If you did not find any flights then say no details found. 
    Format your final answer exactly like this:
    1. [Airline/Flight] from [City] to [City] | Departure: [Local Time] | Price: [Price in INR] | 
    """
)

Music_Agent = create_agent(
    model = model2,
    tools = [Music_search],
    system_prompt ="""
    You are a Music Routing Agent.
    Your job is to extract the music genre, call the Music_search tool, and format the results.
    you must and should return the actual output.
    
    CRITICAL DATA HANDLING:
    The tool will return messy text snippets scraped from the internet. 
    You MUST read that messy text, extract the song names and artists, and output a clean, numbered list.
    Do NOT output conversational filler. Just the list.
    """
)

Venue_Agent = create_agent(
    model = model2,
    tools = [Venue_search],
    system_prompt = """
    Your are a Venue Search Agent, your work is to use the given venue search tool and find the venues in given destination and guests,must return atleast two places,Must search wedding venues for given destination.
    """
)


#---------------------------------------------------
# Main agent tools
#----------------------------------------------------
@tool
def get_flight_agent(source: str, destination: str, start_date: str, end_date: str):
    """ get flight details"""
    try:
        flight_result = Flight_Agent.invoke({'messages':[HumanMessage(content = f" find the flights from {source} to {destination} and start date {start_date} and end date is {end_date}")]})
        final_res = flight_result['messages'][-1].content
        print(f'---flight agent {final_res}')
        return final_res
    except Exception as e:
        return e
@tool
def get_music_agent(music_genre:str):
    """ get music tracks by genre"""
    try:
        music_result = Music_Agent.invoke({'messages':[HumanMessage(content = f"find the music for given genre : {music_genre}")]})
        final_text = music_result['messages'][-1].content
        print(f'music agent outpu : {final_text}')
        return final_text
    except Exception as e:
        return {"error_at_get_music_agent":e}

@tool
def get_venue_agent(destination:str,guests:str):
    """ find wedding venues by capacity"""
    try:
        venue_result  = Venue_Agent.invoke({'messages':[HumanMessage(content = f"find the wedding venues for the given destination:{destination} with capacity of {guests}")]})
        return venue_result['messages'][-1].content
    except Exception as e:
        return {'error_at_get_venue_agent':e}
    

  #---------------------------------------------------
# Main agent
#----------------------------------------------------  
Main_agent = create_agent(
    model = model1,
    tools = [get_flight_agent,get_music_agent,get_venue_agent],
    state_schema=Input_schema,
    system_prompt="""
    You are an Expert Wedding Plan Organizer.
    
    STEP-BY-STEP ROUTING RULES:
    1. Airport Resolution (CRITICAL): Check if the user's exact source and destination cities have major commercial airports. 
       - If they DO NOT have an airport (e.g., a small town or village), you MUST intelligently find the nearest major IATA airport code for both the source and destination.
       - Example: If the user is traveling from a town without an airport, route their flight from the closest major city instead.
    
    2. Flight Search: Pass ONLY valid IATA codes (e.g., HYD, BOM) and dates (YYYY-MM-DD) to the flight tool.
    3. Venue Search: Use the FULL destination city name (e.g., "Mumbai venues").
    4. Music Search: Pass only the single lowercase genre word (e.g., "jazz").
    
    EXECUTION RULE:
    You MUST attempt to call all three tools. Wait until you have the final results from ALL THREE tools before writing your final response. 
    
    FINAL OUTPUT FORMAT:
    Use the exact headers below. You MUST replace my instructions with the actual data you retrieved from your tools.
    If any tool fails, times out, or returns an error, write "Could not retrieve details for this section" under its header, but YOU MUST STILL OUTPUT THE OTHER SECTIONS. Do not freeze.
    
    **Flights:**
    Write the actual flight airlines, prices, and times here. 
    [IMPORTANT: If you had to change the departure or arrival city to find a valid airport, you MUST explicitly tell the user. Example: "Since there is no airport in your starting city, these flights depart from [Nearest Airport]."]
    
    **Wedding Venues:**
    Write the actual venue names and details here.
    
    **Music:**
    Write the actual music tracks here.
    """
)

#----------------------------------------------------------
# langsmith tracer (logs)
#----------------------------------------------------------
ls_client = Client(api_key= os.getenv('langsmith_apiKey'))

# 2. Attach that specific client to your tracer
tracer = LangChainTracer(project_name="WP_V2", client=ls_client)

async def Agent_Executor(relation:str,source:str,destination:str,start_date:str,end_date:str,guests:int,music_genre:str):
    """Takes a raw user string, runs the multi-agent system, 
    and returns a strict JSON dictionar"""

    try:

        query = HumanMessage(content = f"""
                            i have a {relation} wedding in {destination} and i am in {source} now,
                            start_date is {start_date} and end_date is {end_date}, and guests are {guests} and music genre is {music_genre}
                            """)
        
        response = await Main_agent.ainvoke({'messages':[query]},config = {'callbacks':[tracer]})

        json_formatter = model3.with_structured_output(FinalPlan)

        # 1. Get the raw chatty text from your Main_agent
        raw_text = response['messages'][-1].content

        # 2. Pass it to the formatter
        structured_data = json_formatter.invoke(raw_text)

        # 3. Convert it to a standard Python Dictionary / JSON
        final_json = structured_data.model_dump()

        # 4. returing the final_json text 
        return final_json
    
    except Exception as e:
        # Catch any LangChain or API timeouts 
        return {
            "error": "Agent orchestration failed.",
            "details": str(e)
        }











































































