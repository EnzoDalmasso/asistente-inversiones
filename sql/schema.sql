DROP TABLE IF EXISTS movimientos, inversiones, usuarios;


CREATE TABLE usuarios (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre        TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    rol           TEXT NOT NULL CHECK (rol IN ('cliente', 'admin'))
);

CREATE TABLE inversiones (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    usuario_id  BIGINT NOT NULL REFERENCES usuarios(id),
    tipo        TEXT NOT NULL CHECK (tipo IN ('bono', 'accion', 'fci', 'plazo_fijo')),
    instrumento TEXT NOT NULL
);

CREATE TABLE movimientos (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    inversion_id BIGINT NOT NULL REFERENCES inversiones(id),
    tipo         TEXT NOT NULL CHECK (tipo IN ('compra', 'venta', 'renta')),
    monto        NUMERIC(14, 2) NOT NULL CHECK (monto > 0),
    fecha        DATE NOT NULL
);

CREATE INDEX idx_movimientos_inversion_fecha ON movimientos (inversion_id, fecha);
