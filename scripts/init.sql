-- Enable PostGIS extension (spatial database support)
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- Road segments table (imported from OpenStreetMap later)
CREATE TABLE IF NOT EXISTS road_segments (
    id          BIGSERIAL PRIMARY KEY,
    osm_id      BIGINT,
    name        VARCHAR(255),
    road_class  VARCHAR(50),
    lanes       INT DEFAULT 2,
    geometry    GEOMETRY(LINESTRING, 4326),
    health_score        FLOAT DEFAULT 100.0,
    last_inspected      TIMESTAMP,
    last_maintained     TIMESTAMP,
    created_at          TIMESTAMP DEFAULT NOW()
);

-- Defects table - every pothole/crack detected
CREATE TABLE IF NOT EXISTS defects (
    id              BIGSERIAL PRIMARY KEY,
    segment_id      BIGINT REFERENCES road_segments(id) ON DELETE SET NULL,
    defect_class    VARCHAR(50) NOT NULL,
    severity_score  FLOAT NOT NULL,
    confidence      FLOAT,
    bbox_area_ratio FLOAT,
    image_url       TEXT,
    thumbnail_url   TEXT,
    location        GEOMETRY(POINT, 4326) NOT NULL,
    detected_at     TIMESTAMP DEFAULT NOW(),
    reported_by     VARCHAR(50) DEFAULT 'system',
    status          VARCHAR(30) DEFAULT 'open',
    resolved_at     TIMESTAMP,
    notes           TEXT
);

-- Maintenance work orders
CREATE TABLE IF NOT EXISTS maintenance_orders (
    id              BIGSERIAL PRIMARY KEY,
    defect_id       BIGINT REFERENCES defects(id),
    status          VARCHAR(30) DEFAULT 'draft',
    priority        INT DEFAULT 5,
    scheduled_date  DATE,
    completed_date  DATE,
    cost_estimate   FLOAT,
    cost_actual     FLOAT,
    assigned_to     VARCHAR(100),
    notes           TEXT,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- Deterioration predictions
CREATE TABLE IF NOT EXISTS deterioration_predictions (
    id              BIGSERIAL PRIMARY KEY,
    segment_id      BIGINT REFERENCES road_segments(id),
    predicted_at    TIMESTAMP DEFAULT NOW(),
    forecast_date   DATE,
    predicted_score FLOAT,
    risk_category   VARCHAR(30),
    model_version   VARCHAR(20) DEFAULT 'v1.0'
);

-- Spatial indexes for fast geo queries
CREATE INDEX IF NOT EXISTS idx_defects_location  ON defects USING GIST(location);
CREATE INDEX IF NOT EXISTS idx_defects_severity  ON defects(severity_score DESC);
CREATE INDEX IF NOT EXISTS idx_defects_status    ON defects(status);
CREATE INDEX IF NOT EXISTS idx_segments_geometry ON road_segments USING GIST(geometry);

-- Seed a few test road segments (Madurai roads as example)
INSERT INTO road_segments (name, road_class, health_score, geometry) VALUES
('Anna Nagar Main Road',    'urban_arterial', 55.0, ST_GeomFromText('LINESTRING(78.1190 9.9252, 78.1210 9.9265)', 4326)),
('Bypass Road NH-44',       'national_highway', 72.0, ST_GeomFromText('LINESTRING(78.1050 9.9100, 78.1100 9.9150)', 4326)),
('Tallakulam Road',         'local', 38.0, ST_GeomFromText('LINESTRING(78.1300 9.9300, 78.1320 9.9315)', 4326))
ON CONFLICT DO NOTHING;

