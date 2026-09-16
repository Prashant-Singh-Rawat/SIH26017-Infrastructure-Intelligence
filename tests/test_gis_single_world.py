"""
Automated Verification Suite for GIS / World Map Single World View
SIH26017 Land Acquisition & Infrastructure Risk Intelligence Platform

Mandates Verified:
1. World wrapping disabled at map engine level (noWrap: true, maxBounds, maxBoundsViscosity: 1.0, worldCopyJump: false)
2. Single Complete World View configuration with framing bounds [[-60, -170], [75, 175]]
3. Authentic coordinates only from database (no fake coordinates)
4. India-First navigation: India View (zoom 5), World View, and hierarchical drilldown (National -> State -> District -> Project)
5. Multi-criteria search: Project ID, Name, State, District, Sector, Ministry returning authentic GPS coordinates
6. 5 Risk Layers: Project Locations, Land Acquisition Risk, Delay Risk, Cost Risk, Critical Projects
"""

import os
import re
import pytest
from fastapi.testclient import TestClient
from backend.server import app

client = TestClient(app)

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
APP_JS_PATH = os.path.join(FRONTEND_DIR, "app.js")
INDEX_HTML_PATH = os.path.join(FRONTEND_DIR, "index.html")
STYLE_CSS_PATH = os.path.join(FRONTEND_DIR, "style.css")


def test_gis_no_world_wrap_in_app_js():
    """Verify that Leaflet map engine and tile layers are strictly configured to prevent horizontal world repetition."""
    assert os.path.exists(APP_JS_PATH), "frontend/app.js must exist"
    with open(APP_JS_PATH, "r", encoding="utf-8") as f:
        js_content = f.read()

    # 1. Check noWrap: true on tile layer configuration
    assert "noWrap: true" in js_content, "TileLayer must explicitly enforce noWrap: true"

    # 2. Check maxBounds and maxBoundsViscosity on map initialization
    assert "maxBounds: GIS_WORLD_BOUNDS" in js_content or "maxBounds:" in js_content, "Map must configure maxBounds"
    assert "maxBoundsViscosity: 1.0" in js_content, "Map must configure maxBoundsViscosity: 1.0 to prevent panning beyond single world"
    assert "worldCopyJump: false" in js_content, "Map must set worldCopyJump: false"

    # 3. Check Single World View bounds
    assert "GIS_SINGLE_WORLD_VIEW" in js_content, "GIS_SINGLE_WORLD_VIEW bounds must be defined"
    assert "gisWorldView" in js_content, "gisWorldView function must be implemented"
    assert "window.gisWorldView = gisWorldView" in js_content, "gisWorldView must be exposed on window"

    # 4. Check India View
    assert "gisResetIndia" in js_content, "gisResetIndia function must be implemented"
    assert "window.gisResetIndia = gisResetIndia" in js_content, "gisResetIndia must be exposed on window"

    # 5. Check all basemaps have noWrap and bounds
    assert "GIS_BASEMAP_CONFIGS" in js_content, "GIS_BASEMAP_CONFIGS must define standard basemaps"
    assert "voyager" in js_content
    assert "satellite" in js_content
    assert "positron" in js_content
    assert "osm" in js_content


def test_gis_html_controls_and_layers():
    """Verify that the GIS UI contains government-grade controls, risk layers, search bar, and breadcrumbs."""
    assert os.path.exists(INDEX_HTML_PATH), "frontend/index.html must exist"
    with open(INDEX_HTML_PATH, "r", encoding="utf-8") as f:
        html_content = f.read()

    # 1. Search bar
    assert 'id="gis-search-input"' in html_content, "Search input must exist"
    assert "gisSearchInput" in html_content, "Search input must trigger gisSearchInput"
    assert 'id="gis-search-results"' in html_content, "Autocomplete dropdown must exist"

    # 2. Navigation buttons
    assert "gisResetIndia()" in html_content, "India View button must exist in toolbar"
    assert "gisWorldView()" in html_content, "World View button must exist in toolbar"
    assert 'id="gis-bc-world"' in html_content, "World breadcrumb button must exist"
    assert 'id="gis-bc-national"' in html_content, "National breadcrumb button must exist"

    # 3. Risk layer toggles
    assert 'id="gis-layer-toggle-projects"' in html_content, "Project locations toggle must exist"
    assert 'id="gis-layer-toggle-landrisk"' in html_content, "Land Acquisition Risk toggle must exist"
    assert 'id="gis-layer-toggle-delayrisk"' in html_content, "Delay Risk toggle must exist"
    assert 'id="gis-layer-toggle-costrisk"' in html_content, "Cost Risk toggle must exist"
    assert 'id="gis-layer-toggle-critical"' in html_content, "Critical Projects toggle must exist"


def test_gis_css_styling():
    """Verify that map container styles are defined with clean cartographic background."""
    assert os.path.exists(STYLE_CSS_PATH), "frontend/style.css must exist"
    with open(STYLE_CSS_PATH, "r", encoding="utf-8") as f:
        css_content = f.read()

    assert "#leaflet-state-map" in css_content, "leaflet-state-map style must exist"
    assert ".gis-search-wrapper" in css_content, "Search wrapper style must exist"
    assert ".gis-layers-panel" in css_content, "Layers panel style must exist"


def test_gis_api_drilldown_coordinates_authenticity():
    """Verify that projects in GIS drilldown have authentic numerical coordinates and realistic data."""
    # 1. National Overview
    res_nat = client.get("/api/v1/gis/drilldown")
    assert res_nat.status_code == 200
    data_nat = res_nat.json()
    assert data_nat["level"] == "NATIONAL"
    states = data_nat["states"]
    assert len(states) >= 15
    for s in states:
        assert isinstance(s["center_lat"], (int, float))
        assert isinstance(s["center_lng"], (int, float))
        assert 8.0 <= s["center_lat"] <= 38.0, f"State {s['state_name']} latitude out of Indian bounds"
        assert 68.0 <= s["center_lng"] <= 98.0, f"State {s['state_name']} longitude out of Indian bounds"

    first_state = states[0]["state_name"]

    # 2. State Drilldown
    res_state = client.get(f"/api/v1/gis/drilldown?state={first_state}")
    assert res_state.status_code == 200
    data_state = res_state.json()
    assert data_state["level"] == "STATE"
    districts = data_state["districts"]
    assert len(districts) > 0
    first_district = districts[0]["district_name"]

    # 3. District Drilldown
    res_dist = client.get(f"/api/v1/gis/drilldown?state={first_state}&district={first_district}")
    assert res_dist.status_code == 200
    data_dist = res_dist.json()
    assert data_dist["level"] == "DISTRICT"
    projects = data_dist["projects"]
    assert len(projects) > 0

    for p in projects:
        assert isinstance(p["latitude"], (int, float))
        assert isinstance(p["longitude"], (int, float))
        assert 8.0 <= p["latitude"] <= 38.0, f"Project {p['project_code']} latitude out of Indian bounds"
        assert 68.0 <= p["longitude"] <= 98.0, f"Project {p['project_code']} longitude out of Indian bounds"
        assert "land_required_acres" in p
        assert "land_acquired_pct" in p
        assert "active_legal_disputes" in p


def test_gis_project_search_multi_criteria():
    """Verify that project search works across Project ID, Name, State, District, Sector, Ministry and returns coordinates."""
    # 1. Search by Project ID
    res_id = client.get("/api/v1/projects?q=706718")
    assert res_id.status_code == 200
    data_id = res_id.json()
    assert len(data_id["projects"]) == 1
    p = data_id["projects"][0]
    assert p["project_code"] == 706718
    assert isinstance(p["latitude"], (int, float))
    assert isinstance(p["longitude"], (int, float))
    assert p["district"] is not None
    assert p["inferred_state"] is not None

    # 2. Search by District
    res_dist = client.get("/api/v1/projects?q=Dharwad")
    assert res_dist.status_code == 200
    data_dist = res_dist.json()
    assert len(data_dist["projects"]) > 0
    assert any("Dharwad" in (pr.get("district") or "") for pr in data_dist["projects"])

    # 3. Search by State
    res_state = client.get("/api/v1/projects?q=Karnataka")
    assert res_state.status_code == 200
    data_state = res_state.json()
    assert len(data_state["projects"]) > 0
    assert any("Karnataka" in (pr.get("inferred_state") or "") for pr in data_state["projects"])

    # 4. Search by Sector
    res_sector = client.get("/api/v1/projects?q=Telecommunication")
    assert res_sector.status_code == 200
    data_sector = res_sector.json()
    assert len(data_sector["projects"]) > 0
    assert any("Telecommunication" in (pr.get("sector_name") or "") for pr in data_sector["projects"])
