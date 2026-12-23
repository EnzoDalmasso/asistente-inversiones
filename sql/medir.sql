EXPLAIN ANALYZE
SELECT m.id, m.tipo, m.monto, m.fecha
FROM movimientos m
JOIN inversiones i ON i.id = m.inversion_id
WHERE i.usuario_id = 1
ORDER BY m.fecha DESC, m.id DESC
LIMIT 20;