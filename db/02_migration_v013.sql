-- Migration auf Schema v0.13: Länderliste und neue Profilspalten.
-- Für eine bestehende Datenbank (die Daten bleiben erhalten). Nur einmal ausführen.
-- Danach 03_id_land_daten.sql ausführen.

CREATE TABLE IF NOT EXISTS id_land (
    id_land               INT(11)       NOT NULL,
    reihenfolge           INT(11)       NOT NULL,
    land_de               VARCHAR(255)  NOT NULL,
    land_en               VARCHAR(255)  NOT NULL,
    iso_code              VARCHAR(5)    NULL,
    zeitpunkt_erstellung  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    zeitpunkt_aenderung   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_land)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

ALTER TABLE profil
    ADD COLUMN IF NOT EXISTS anrede           VARCHAR(20)  NULL,
    ADD COLUMN IF NOT EXISTS familienstand    VARCHAR(30)  NULL,
    ADD COLUMN IF NOT EXISTS plz              VARCHAR(10)  NULL,
    ADD COLUMN IF NOT EXISTS id_land          INT(11)      NULL,
    ADD COLUMN IF NOT EXISTS id_nationalitaet INT(11)      NULL,
    ADD COLUMN IF NOT EXISTS mobilnummer      VARCHAR(50)  NULL;

ALTER TABLE profil
    ADD CONSTRAINT fk_profil_land FOREIGN KEY (id_land) REFERENCES id_land (id_land),
    ADD CONSTRAINT fk_profil_nationalitaet FOREIGN KEY (id_nationalitaet) REFERENCES id_land (id_land);