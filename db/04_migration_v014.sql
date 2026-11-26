-- Migration auf Schema v0.14: freiwillige Felder nach Tätigkeit.
-- Für eine bestehende Datenbank (die Daten bleiben erhalten). Kann mehrfach ausgeführt werden.

ALTER TABLE profil
    ADD COLUMN IF NOT EXISTS taille                    INT(11)        NULL,
    ADD COLUMN IF NOT EXISTS huefte                    INT(11)        NULL,
    ADD COLUMN IF NOT EXISTS kuenstlername             VARCHAR(100)   NULL,
    ADD COLUMN IF NOT EXISTS schauspielausbildung      VARCHAR(300)   NULL,
    ADD COLUMN IF NOT EXISTS vita                      VARCHAR(1000)  NULL,
    ADD COLUMN IF NOT EXISTS sportarten                VARCHAR(300)   NULL,
    ADD COLUMN IF NOT EXISTS musikalische_faehigkeiten VARCHAR(300)   NULL,
    ADD COLUMN IF NOT EXISTS kinderanzahl              INT(11)        NULL,
    ADD COLUMN IF NOT EXISTS zwilling                  VARCHAR(10)    NULL,
    ADD COLUMN IF NOT EXISTS bemerkungen               VARCHAR(500)   NULL;