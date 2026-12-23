INSERT INTO usuarios (nombre, email, password_hash, rol)
SELECT 'Cliente ' || n, 'cliente' || n || '@ejemplo.com', 'sin-login', 'cliente'
FROM generate_series(1, 1000) AS n;

INSERT INTO inversiones (usuario_id, tipo, instrumento)
SELECT id, 'bono', 'BONO-' || id
FROM usuarios
WHERE password_hash = 'sin-login';

INSERT INTO movimientos (inversion_id, tipo, monto, fecha)
SELECT i.id, 'compra', round((random() * 100000 + 1)::numeric, 2),
       DATE '2020-01-01' + (random() * 2500)::int
FROM inversiones i
CROSS JOIN generate_series(1, 200) AS n;

ANALYZE;