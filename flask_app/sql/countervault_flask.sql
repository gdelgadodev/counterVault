-- =====================================================================
-- CounterVault - Base de datos para la app Flask
-- =====================================================================
-- Este script NO modifica la base original `countervault` ni los
-- archivos DB/countervault.sql y DB/consultas_countervault.sql.
-- Crea una base aparte, `countervault_flask`, con las MISMAS tablas y
-- columnas que diseñaron, más estos ajustes (todos explicados en
-- CAMBIOS.md):
--
--   1. Claves foráneas de `usuario` dadas vuelta: en el script original
--      `usuario.id` apuntaba a `subasta.usuario_id`, `oferta.usuario_id`,
--      etc. Eso impide registrar un usuario nuevo (MariaDB exige que ya
--      exista una subasta de ese usuario). Acá son al revés:
--      `subasta.usuario_id` -> `usuario.id`, y lo mismo en oferta,
--      datos_pago y transaccion_saldo.
--   2. `armas` suma dos columnas que la interfaz ya pedía:
--        - `arma`: el modelo (AWP, AK-47, KARAMBIT...), para el filtro
--          "Tipos de Arma" y el formulario de Crear Subasta.
--        - `floatValor`: el float de la skin (el modal lo muestra y el
--          filtro/slider de Float lo usa).
--   3. `usuario.mail` y `usuario.nombreDeUsuario` son UNIQUE (no puede
--      haber dos cuentas con el mismo mail o nombre).
--   4. Las contraseñas siguen en texto plano, como en su script y como
--      en los ejemplos de la cátedra (08_turnos_integrado). Ver CAMBIOS.md.
--   5. Las fechas de fin de las subastas de ejemplo son relativas a hoy
--      (NOW() + N días); las originales (junio/julio 2026) ya vencieron.
--   6. No se cargan datos de tarjetas en `datos_pago` (la tabla existe
--      igual). Ver CAMBIOS.md.
--
-- Uso (XAMPP / phpMyAdmin): pestaña "Importar" y elegir este archivo,
-- o desde consola:  mysql -u root < countervault_flask.sql
-- =====================================================================

DROP DATABASE IF EXISTS countervault_flask;
CREATE DATABASE countervault_flask CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE countervault_flask;

-- ---------------------------------------------------------------------
-- Tablas (mismas columnas que DB/countervault.sql salvo lo indicado)
-- ---------------------------------------------------------------------

CREATE TABLE `estado_arma` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `estado` varchar(300) NOT NULL,
  `float_wear` float NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `armas` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `estado_id` int(11) NOT NULL,
  `nombre` varchar(300) NOT NULL,
  `tipoArma` enum('Rifles','Knives','Gloves','Submachine Guns','Pistols','Agents','Shotguns','Machine Guns') NOT NULL,
  `rareza` enum('Contraband','Covert','Classified','Restricted','Mil-Spec','Industrial-Grade','Consumer-Grade') NOT NULL,
  `rutaImagen` varchar(300) NOT NULL,
  `arma` varchar(100) NOT NULL,          -- NUEVA (ajuste 2)
  `floatValor` float NOT NULL,           -- NUEVA (ajuste 2)
  PRIMARY KEY (`id`),
  KEY `estado_id` (`estado_id`),
  CONSTRAINT `fk_estado_id_a_estado_arma` FOREIGN KEY (`estado_id`) REFERENCES `estado_arma` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `pais` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(300) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `usuario` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `mail` varchar(300) NOT NULL,
  `contraseña` varchar(300) NOT NULL,
  `nombreDeUsuario` varchar(300) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_usuario_mail` (`mail`),                 -- ajuste 3
  UNIQUE KEY `uq_usuario_nombre` (`nombreDeUsuario`)     -- ajuste 3
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `subasta` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `arma_id` int(11) NOT NULL,
  `precioMinimo` float NOT NULL,
  `tiempo` datetime NOT NULL,            -- fecha y hora en que termina
  `estado` enum('Activa','Finalizada','Cancelada') NOT NULL,
  `usuario_id` int(11) DEFAULT NULL,     -- vendedor
  PRIMARY KEY (`id`),
  KEY `arma_id` (`arma_id`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `fk_subasta_arma_id` FOREIGN KEY (`arma_id`) REFERENCES `armas` (`id`),
  CONSTRAINT `fk_subasta_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`)   -- ajuste 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `oferta` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `usuario_id` int(11) DEFAULT NULL,
  `subasta_id` int(11) NOT NULL,
  `valor` float NOT NULL,
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  KEY `subasta_id` (`subasta_id`),
  CONSTRAINT `fk_oferta_subasta` FOREIGN KEY (`subasta_id`) REFERENCES `subasta` (`id`),
  CONSTRAINT `fk_oferta_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`)    -- ajuste 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `datos_pago` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `usuario_id` int(11) NOT NULL,
  `formaDePago` enum('MasterCard','Visa') NOT NULL,
  `nTarjeta` int(11) NOT NULL,
  `caducidadTarjeta` date NOT NULL,
  `cvv` int(11) NOT NULL,
  `titular` varchar(300) NOT NULL,
  `id_pais` int(11) NOT NULL,
  `cp` varchar(300) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  KEY `id_pais` (`id_pais`),
  CONSTRAINT `fk_datos_pago_pais` FOREIGN KEY (`id_pais`) REFERENCES `pais` (`id`),
  CONSTRAINT `fk_datos_pago_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`) -- ajuste 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `transaccion_saldo` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `tipo` enum('Ingreso','Gastos') NOT NULL,
  `valor` float NOT NULL,
  `usuario_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  CONSTRAINT `fk_transaccion_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`) -- ajuste 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- ---------------------------------------------------------------------
-- Datos de ejemplo (basados en DB/consultas_countervault.sql)
-- ---------------------------------------------------------------------

INSERT INTO estado_arma (id, estado, float_wear) VALUES
(1, 'Factory New', 0.07),
(2, 'Minimal Wear', 0.15),
(3, 'Field-Tested', 0.38),
(4, 'Well-Worn', 0.45),
(5, 'Battle-Scarred', 1.0);

INSERT INTO pais (id, nombre) VALUES
(1, 'Argentina'), (2, 'Brasil'), (3, 'Chile'), (4, 'Colombia'),
(5, 'México'), (6, 'Peru'), (7, 'Venezuela'), (8, 'Uruguay');

-- Mismos usuarios y contraseñas de ejemplo que el script original.
INSERT INTO usuario (id, mail, `contraseña`, nombreDeUsuario) VALUES
(1, 'juanperez@example.com', 'password123', 'JuanPerez'),
(2, 'mariagomez@example.com', 'password456', 'MariaGomez'),
(3, 'carlosrodriguez@example.com', 'password789', 'CarlosRodriguez'),
(4, 'anamartinez@example.com', 'password321', 'AnaMartinez'),
(5, 'luisfernandez@example.com', 'password654', 'LuisFernandez'),
(6, 'sofialopez@example.com', 'password987', 'SofiaLopez'),
(7, 'miguelsanchez@example.com', 'password432', 'MiguelSanchez'),
(8, 'lauragarcia@example.com', 'password765', 'LauraGarcia');

-- Las 8 armas originales (nombre con el formato de las tarjetas del HTML,
-- float tomado de los modales de dashboard.html) + las 6 imágenes que ya
-- estaban en images/ pero no tenían subasta.
INSERT INTO armas (id, estado_id, nombre, tipoArma, rareza, rutaImagen, arma, floatValor) VALUES
(1, 1, 'AWP - Asiimov', 'Rifles', 'Covert', 'images/Skins CS2/Rifles/AWP/awpasiimov.png', 'AWP', 0.013412),
(2, 3, 'AK-47 - Fire Serpent', 'Rifles', 'Covert', 'images/Skins CS2/Rifles/AK-47/AK47 fire serpent.png', 'AK-47', 0.313412),
(3, 2, 'M4A4 - Howl', 'Rifles', 'Contraband', 'images/Skins CS2/Rifles/M4A4/M4A4 howl.png', 'M4A4', 0.073412),
(4, 5, 'Butterfly Knife - Marble Fade', 'Knives', 'Covert', 'images/Skins CS2/Knives/BUTTERFLY/BUTTERFLY marble fade.png', 'BUTTERFLY', 0.713412),
(5, 2, 'USP-S - Kill Confirmed', 'Pistols', 'Covert', 'images/Skins CS2/Pistols/USP-S/USP kill confirmed.png', 'USP-S', 0.113412),
(6, 5, 'M9 Bayonet - Gamma Doppler', 'Knives', 'Covert', 'images/Skins CS2/Knives/M9 BAYONET/M9 gamma doppler.png', 'M9 BAYONET', 0.50342),
(7, 1, 'M4A1-S - Knight', 'Rifles', 'Classified', 'images/Skins CS2/Rifles/M4A1-S/M4A1-S knight.png', 'M4A1-S', 0.023412),
(8, 1, 'MAC-10 - Stalker', 'Submachine Guns', 'Covert', 'images/Skins CS2/Submachine Guns/MAC-10/MAC 10 stalker.png', 'MAC-10', 0.033412),
(9, 1, 'Bayonet - Fade', 'Knives', 'Covert', 'images/Skins CS2/Knives/BAYONET/Bayonet Fade.png', 'BAYONET', 0.012),
(10, 1, 'Shadow Daggers - Gamma Doppler Emerald', 'Knives', 'Covert', 'images/Skins CS2/Knives/DAGGERS/DAGGERS gamma doppler emerald.png', 'DAGGERS', 0.031),
(11, 3, 'Karambit - Lore', 'Knives', 'Covert', 'images/Skins CS2/Knives/KARAMBIT/Karambit Lore.png', 'KARAMBIT', 0.251),
(12, 1, 'CZ75-Auto - Chalice', 'Pistols', 'Classified', 'images/Skins CS2/Pistols/CZ75-AUTO/CZ75 AUTO chalice.png', 'CZ75-Auto', 0.065),
(13, 3, 'Galil AR - Eco', 'Rifles', 'Classified', 'images/Skins CS2/Rifles/GALIL-AR/Galil eco.png', 'GALIL-AR', 0.162),
(14, 4, 'SG 553 - Integrale', 'Rifles', 'Covert', 'images/Skins CS2/Rifles/SG/SG integrale.png', 'SG', 0.391);

-- precioMinimo = oferta mínima de cada modal del HTML original.
-- tiempo = fecha de fin, relativa a hoy (ajuste 5).
INSERT INTO subasta (id, arma_id, precioMinimo, tiempo, estado, usuario_id) VALUES
(1, 1, 46.0, NOW() + INTERVAL 1 DAY, 'Activa', 1),
(2, 2, 900.0, NOW() + INTERVAL 2 DAY, 'Activa', 2),
(3, 3, 12600.0, NOW() + INTERVAL 3 DAY, 'Activa', 3),
(4, 4, 2390.0, NOW() + INTERVAL 30 HOUR, 'Activa', 4),
(5, 5, 130.0, NOW() + INTERVAL 20 HOUR, 'Activa', 5),
(6, 6, 190.0, NOW() + INTERVAL 4 DAY, 'Activa', 6),
(7, 7, 100.0, NOW() + INTERVAL 12 HOUR, 'Activa', 7),
(8, 8, 20.0, NOW() + INTERVAL 5 DAY, 'Activa', 8),
(9, 9, 450.0, NOW() + INTERVAL 6 DAY, 'Activa', 1),
(10, 10, 210.0, NOW() + INTERVAL 2 DAY, 'Activa', 2),
(11, 11, 1500.0, NOW() + INTERVAL 3 DAY, 'Activa', 3),
(12, 12, 35.0, NOW() + INTERVAL 18 HOUR, 'Activa', 4),
(13, 13, 8.0, NOW() + INTERVAL 1 DAY, 'Activa', 5),
(14, 14, 12.0, NOW() + INTERVAL 7 DAY, 'Activa', 6);

-- En el script original cada usuario ofertaba en SU PROPIA subasta;
-- la app no lo permite, así que las ofertas de ejemplo son de otro usuario.
INSERT INTO oferta (id, usuario_id, subasta_id, valor) VALUES
(1, 2, 1, 46.0),
(2, 3, 2, 900.0),
(3, 1, 4, 2390.0),
(4, 6, 5, 130.0),
(5, 5, 6, 190.0),
(6, 8, 7, 100.0),
(7, 7, 8, 20.0);

-- Mismas transacciones que el script original. Las de ejemplo dejan
-- saldos chicos o negativos, así que se suma un ingreso a cada usuario
-- para poder probar las ofertas.
INSERT INTO transaccion_saldo (id, tipo, valor, usuario_id) VALUES
(1, 'Ingreso', 1000.0, 1),
(2, 'Gastos', 46.0, 1),
(3, 'Ingreso', 2000.0, 2),
(4, 'Gastos', 900.0, 2),
(5, 'Ingreso', 5000.0, 3),
(6, 'Gastos', 12600.0, 3),
(7, 'Ingreso', 3000.0, 4),
(8, 'Gastos', 2390.0, 4),
(9, 'Ingreso', 1500.0, 5),
(10, 'Gastos', 130.0, 5),
(11, 'Ingreso', 2500.0, 6),
(12, 'Gastos', 190.0, 6),
(13, 'Ingreso', 1200.0, 7),
(14, 'Gastos', 100.0, 7),
(15, 'Ingreso', 800.0, 8),
(16, 'Gastos', 20.0, 8),
(17, 'Ingreso', 20000.0, 1),
(18, 'Ingreso', 20000.0, 2),
(19, 'Ingreso', 20000.0, 3),
(20, 'Ingreso', 20000.0, 4),
(21, 'Ingreso', 20000.0, 5),
(22, 'Ingreso', 20000.0, 6),
(23, 'Ingreso', 20000.0, 7),
(24, 'Ingreso', 20000.0, 8);
