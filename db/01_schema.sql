CREATE TABLE id_haarfarbe (
    id_haarfarbe          INT(11)       NOT NULL,
    reihenfolge           INT(11)       NOT NULL,
    haarfarbe_de          VARCHAR(255)  NOT NULL,
    haarfarbe_en          VARCHAR(255)  NOT NULL,
    zeitpunkt_erstellung  DATETIME      NOT NULL,
    zeitpunkt_aenderung   DATETIME      NOT NULL,
    PRIMARY KEY (id_haarfarbe)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE id_haarlaenge (
    id_haarlaenge         INT(11)       NOT NULL,
    reihenfolge           INT(11)       NOT NULL,
    haarlaenge_de         VARCHAR(255)  NOT NULL,
    haarlaenge_en         VARCHAR(255)  NOT NULL,
    zeitpunkt_erstellung  DATETIME      NOT NULL,
    zeitpunkt_aenderung   DATETIME      NOT NULL,
    PRIMARY KEY (id_haarlaenge)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE id_augenfarbe (
    id_augenfarbe          INT(11)       NOT NULL,
    reihenfolge           INT(11)       NOT NULL,
    augenfarbe_de          VARCHAR(255)  NOT NULL,
    augenfarbe_en          VARCHAR(255)  NOT NULL,
    zeitpunkt_erstellung  DATETIME      NOT NULL,
    zeitpunkt_aenderung   DATETIME      NOT NULL,
    PRIMARY KEY (id_augenfarbe)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE id_konfektion (
    id_konfektion         INT(11)       NOT NULL,
    reihenfolge           INT(11)       NOT NULL,
    konfektion_de          VARCHAR(255)  NOT NULL,
    konfektion_en          VARCHAR(255)  NOT NULL,
    zeitpunkt_erstellung  DATETIME      NOT NULL,
    zeitpunkt_aenderung   DATETIME      NOT NULL,
    PRIMARY KEY (id_konfektion)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE id_beruf (
    id_beruf              INT(11)       NOT NULL,
    reihenfolge           INT(11)       NOT NULL,
    beruf_de              VARCHAR(255)  NOT NULL,
    beruf_en              VARCHAR(255)  NOT NULL,
    zeitpunkt_erstellung  DATETIME      NOT NULL,
    zeitpunkt_aenderung   DATETIME      NOT NULL,
    PRIMARY KEY (id_beruf)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE id_sprache (
    id_sprache            INT(11)       NOT NULL,
    reihenfolge           INT(11)       NOT NULL,
    sprache_de           VARCHAR(255)  NOT NULL,
    sprache_en           VARCHAR(255)  NOT NULL,
    zeitpunkt_erstellung  DATETIME      NOT NULL,
    zeitpunkt_aenderung   DATETIME      NOT NULL,
    PRIMARY KEY (id_sprache)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE id_sprachlevel (
    id_sprachlevel         INT(11)       NOT NULL,
    reihenfolge           INT(11)       NOT NULL,
    sprachlevel_de         VARCHAR(255)  NOT NULL,
    sprachlevel_en           VARCHAR(255)  NOT NULL,
    zeitpunkt_erstellung  DATETIME      NOT NULL,
    zeitpunkt_aenderung   DATETIME      NOT NULL,
    PRIMARY KEY (id_sprachlevel)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE id_konfektionsgroesse (
    id_konfektionsgroesse INT(11)       NOT NULL,
    reihenfolge           INT(11)       NOT NULL,
    konfektionsgroesse    SMALLINT(11)  NOT NULL,
    zeitpunkt_erstellung  DATETIME      NOT NULL,
    zeitpunkt_aenderung   DATETIME      NOT NULL,
    PRIMARY KEY (id_konfektionsgroesse)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE id_land (
    id_land               INT(11)       NOT NULL,
    reihenfolge           INT(11)       NOT NULL,
    land_de               VARCHAR(255)  NOT NULL,
    land_en               VARCHAR(255)  NOT NULL,
    iso_code              VARCHAR(5)    NULL,
    zeitpunkt_erstellung  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    zeitpunkt_aenderung   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_land)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE id_starboxx_aussehen (
    id_starboxx_aussehen  VARCHAR(50)   NOT NULL,
    reihenfolge           INT(11)       NOT NULL,
    aussehen_text         VARCHAR(255)  NOT NULL,
    aussehen_text_en      VARCHAR(255)  NOT NULL,
    PRIMARY KEY (id_starboxx_aussehen)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sessions (
    id_session            INT(11)       NOT NULL AUTO_INCREMENT,
    session_token         VARCHAR(64)   NOT NULL,
    status                ENUM('in_progress','completed','synced')    NOT NULL DEFAULT 'in_progress',
    einwilligung_at       DATETIME      NULL,
    anmeldung_fuer        ENUM('selbst','kind')              NULL,
    zustimmung_eltern_at  DATETIME      NULL,
    gesperrt_at           DATETIME      NULL,
    updated_at            DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    completed_at          DATETIME      NULL,
    synced_at             DATETIME      NULL,
    created_at            DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_session),
    UNIQUE KEY uq_sessions_token (session_token )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE messages (
    id_messages  INT(11)     NOT NULL AUTO_INCREMENT,
    id_session   INT(11)     NOT NULL,
    rolle        ENUM('user','assistant')    NOT NULL,
    inhalt       TEXT         NOT NULL,
    created_at   DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_messages),
    CONSTRAINT fk_messages_session FOREIGN KEY (id_session)
        REFERENCES sessions (id_session) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE fotos (
    id_fotos       INT(11)    NOT NULL AUTO_INCREMENT,
    id_session     INT(11)    NOT NULL,
    dateiname      VARCHAR(255)        NOT NULL,
    pfad           VARCHAR(500)        NOT NULL,
    mime_typ       VARCHAR(50)       NOT NULL,
    groesse_bytes  INT(11)        NOT NULL,
    created_at     DATETIME   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_fotos),
    CONSTRAINT fk_fotos_session FOREIGN KEY (id_session)
        REFERENCES sessions (id_session) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE profil (
    id_profil                  INT(11)        NOT NULL AUTO_INCREMENT,
    id_session                 INT(11)        NOT NULL,
    geburtsdatum               DATE            NULL,
    strasse_hausnummer         VARCHAR(255)   NULL,
    telefonnummer              VARCHAR(50)    NULL,
    email                      VARCHAR(254)   NULL,
    vorname                    VARCHAR(100)   NULL,
    nachname                   VARCHAR(100)   NULL,
    wohnort                    VARCHAR(100)   NULL,
    faehigkeiten               VARCHAR(500)   NULL,
    dialekte                   VARCHAR(255)   NULL,
    projekt_rubriken           VARCHAR(255)   NULL,
    id_haarfarbe               INT(11)        NULL,
    id_haarlaenge              INT(11)        NULL,
    id_augenfarbe              INT(11)        NULL,
    koerpergroesse             INT(11)        NULL,
    gewicht                    INT(11)        NULL,
    id_konfektion              INT(11)        NULL,
    id_konfektionsgroesse      INT(11)        NULL,
    brustumfang                INT(11)        NULL,
    schuhgroesse               DECIMAL (3,1)  NULL,
    beruf_freitext             VARCHAR(255)   NULL,
    anrede                     VARCHAR(20)    NULL,
    familienstand              VARCHAR(30)    NULL,
    plz                        VARCHAR(10)    NULL,
    id_land                    INT(11)        NULL,
    id_nationalitaet           INT(11)        NULL,
    mobilnummer                VARCHAR(50)    NULL,
    taille                     INT(11)        NULL,
    huefte                     INT(11)        NULL,
    kuenstlername              VARCHAR(100)   NULL,
    schauspielausbildung       VARCHAR(300)   NULL,
    vita                       VARCHAR(1000)  NULL,
    sportarten                 VARCHAR(300)   NULL,
    musikalische_faehigkeiten  VARCHAR(300)   NULL,
    kinderanzahl               INT(11)        NULL,
    zwilling                   VARCHAR(10)    NULL,
    bemerkungen                VARCHAR(500)   NULL,
    PRIMARY KEY (id_profil),
    UNIQUE KEY uq_profil_session (id_session),
    CONSTRAINT fk_profil_session FOREIGN KEY (id_session)
        REFERENCES sessions (id_session) ON DELETE CASCADE,
        CONSTRAINT fk_profil_haarfarbe FOREIGN KEY (id_haarfarbe)
        REFERENCES id_haarfarbe (id_haarfarbe),
    CONSTRAINT fk_profil_haarlaenge FOREIGN KEY (id_haarlaenge)
        REFERENCES id_haarlaenge (id_haarlaenge),
    CONSTRAINT fk_profil_augenfarbe FOREIGN KEY (id_augenfarbe)
        REFERENCES id_augenfarbe (id_augenfarbe),
    CONSTRAINT fk_profil_konfektion FOREIGN KEY (id_konfektion)
        REFERENCES id_konfektion (id_konfektion),
    CONSTRAINT fk_profil_konfektionsgroesse FOREIGN KEY (id_konfektionsgroesse)
        REFERENCES id_konfektionsgroesse (id_konfektionsgroesse),
    CONSTRAINT fk_profil_land FOREIGN KEY (id_land)
        REFERENCES id_land (id_land),
    CONSTRAINT fk_profil_nationalitaet FOREIGN KEY (id_nationalitaet)
        REFERENCES id_land (id_land)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE profil_sprache (
    id_profil       INT(11)  NOT NULL,
    id_sprache      INT(11)  NOT NULL,
    id_sprachlevel  INT(11)   NULL,
    reihenfolge     TINYINT UNSIGNED  NOT NULL DEFAULT 1,
    PRIMARY KEY (id_profil,id_sprache ),
    CONSTRAINT fk_profil_sprache_profil FOREIGN KEY (id_profil)
        REFERENCES profil (id_profil) ON DELETE CASCADE,
    CONSTRAINT fk_profil_sprache_sprache FOREIGN KEY (id_sprache)
        REFERENCES id_sprache (id_sprache),
    CONSTRAINT fk_profil_sprache_level FOREIGN KEY (id_sprachlevel)
        REFERENCES id_sprachlevel(id_sprachlevel )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE profil_taetigkeit (
    id_profil  INT(11)  NOT NULL,
    id_beruf   INT(11)  NOT NULL,
    PRIMARY KEY (id_profil, id_beruf),
    CONSTRAINT fk_profil_taetigkeit_profil FOREIGN KEY (id_profil)
        REFERENCES profil (id_profil) ON DELETE CASCADE,
    CONSTRAINT fk_profil_taetigkeit_beruf FOREIGN KEY (id_beruf)
        REFERENCES id_beruf (id_beruf)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE profil_aussehen_typ (
    id_profil             INT(11)  NOT NULL,
    id_starboxx_aussehen  VARCHAR (50)   NOT NULL,
    PRIMARY KEY (id_profil, id_starboxx_aussehen),
    CONSTRAINT fk_profil_aussehen_typ_profil FOREIGN KEY (id_profil)
        REFERENCES profil (id_profil) ON DELETE CASCADE,
    CONSTRAINT fk_profil_aussehen_typ_aussehen FOREIGN KEY (id_starboxx_aussehen)
        REFERENCES id_starboxx_aussehen (id_starboxx_aussehen)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE profil_social_media (
    id_profil_social_media  INT(11)  NOT NULL AUTO_INCREMENT,
    id_profil               INT(11)  NOT NULL,
    plattform               VARCHAR(255)   NOT NULL,
    profilname              VARCHAR(255)  NOT NULL,
    PRIMARY KEY (id_profil_social_media),
        CONSTRAINT fk_profil_social_media_profil FOREIGN KEY (id_profil)
        REFERENCES profil (id_profil) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE llm_nutzung (
    id_llm_nutzung  INT(11)         NOT NULL AUTO_INCREMENT,
    modell          VARCHAR(64)     NOT NULL,
    eingabe_tokens  INT(11)         NOT NULL,
    ausgabe_tokens  INT(11)         NOT NULL,
    kosten_usd      DECIMAL(12,8)   NOT NULL,
    created_at      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_llm_nutzung)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE session_uebersprungen (
    id_session  INT(11)      NOT NULL,
    field_id    VARCHAR(64)  NOT NULL,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_session, field_id),
    CONSTRAINT fk_session_uebersprungen_session FOREIGN KEY (id_session)
        REFERENCES sessions (id_session) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;