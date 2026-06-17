-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 16-06-2026 a las 00:23:00
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `countervault`
--

DESCRIBE armas;
DESCRIBE datos_pago;
DESCRIBE estado_arma;
DESCRIBE oferta;
DESCRIBE pais;
DESCRIBE subasta;
DESCRIBE transaccion_saldo;
DESCRIBE usuario;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `armas`
--

CREATE TABLE `armas` (
  `id` int(11) NOT NULL,
  `id_arma` int(11) NOT NULL,
  `estado_id` int(11) NOT NULL,
  `nombre` varchar(300) NOT NULL,
  `tipoArma` enum('Rifles','Knives','Gloves','Submachine Guns','Pistols','Agents','Shotguns','Machine Guns') NOT NULL,
  `rareza` enum('Contraband','Covert','Classified','Restricted','Mil-Spec','Industrial-Grade','Consumer-Grade') NOT NULL,
  `rutaImagen` varchar(300) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `datos_pago`
--

CREATE TABLE `datos_pago` (
  `id` int(11) NOT NULL,
  `usuario_id` int(11) NOT NULL,
  `formaDePago` enum('MasterCard','Visa') NOT NULL,
  `nTarjeta` int(11) NOT NULL,
  `caducidadTarjeta` date NOT NULL,
  `cvv` int(11) NOT NULL,
  `titular` varchar(300) NOT NULL,
  `id_pais` int(11) NOT NULL,
  `cp` varchar(300) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `estado_arma`
--

CREATE TABLE `estado_arma` (
  `id` int(11) NOT NULL,
  `estado` varchar(300) NOT NULL,
  `float_wear` float NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `oferta`
--

CREATE TABLE `oferta` (
  `id` int(11) NOT NULL,
  `usuario_id` int(11) DEFAULT NULL,
  `subasta_id` int(11) NOT NULL,
  `valor` float NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pais`
--

CREATE TABLE `pais` (
  `id` int(11) NOT NULL,
  `nombre` varchar(300) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `subasta`
--

CREATE TABLE `subasta` (
  `id` int(11) NOT NULL,
  `arma_id` int(11) NOT NULL,
  `precioMinimo` float NOT NULL,
  `tiempo` datetime NOT NULL,
  `estado` enum('Activa','Finalizada','Cancelada') NOT NULL,
  `usuario_id` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `transaccion_saldo`
--

CREATE TABLE `transaccion_saldo` (
  `id` int(11) NOT NULL,
  `tipo` enum('Ingreso','Gastos') NOT NULL,
  `valor` float NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuario`
--

CREATE TABLE `usuario` (
  `id` int(11) NOT NULL,
  `mail` varchar(300) NOT NULL,
  `contraseña` varchar(300) NOT NULL,
  `nombreDeUsuario` varchar(300) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `armas`
--
ALTER TABLE `armas`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `id_arma` (`id_arma`),
  ADD KEY `estado_id` (`estado_id`);

--
-- Indices de la tabla `datos_pago`
--
ALTER TABLE `datos_pago`
  ADD PRIMARY KEY (`id`),
  ADD KEY `usuario_id` (`usuario_id`),
  ADD KEY `id_pais` (`id_pais`);

--
-- Indices de la tabla `estado_arma`
--
ALTER TABLE `estado_arma`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `oferta`
--
ALTER TABLE `oferta`
  ADD PRIMARY KEY (`id`),
  ADD KEY `usuario_id` (`usuario_id`),
  ADD KEY `subasta_id` (`subasta_id`);

--
-- Indices de la tabla `pais`
--
ALTER TABLE `pais`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `subasta`
--
ALTER TABLE `subasta`
  ADD PRIMARY KEY (`id`),
  ADD KEY `arma_id` (`arma_id`),
  ADD KEY `usuario_id` (`usuario_id`),
  ADD KEY `arma_id_2` (`arma_id`);

--
-- Indices de la tabla `transaccion_saldo`
--
ALTER TABLE `transaccion_saldo`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `usuario`
--
ALTER TABLE `usuario`
  ADD PRIMARY KEY (`id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `datos_pago`
--
ALTER TABLE `datos_pago`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `estado_arma`
--
ALTER TABLE `estado_arma`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `oferta`
--
ALTER TABLE `oferta`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `pais`
--
ALTER TABLE `pais`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `subasta`
--
ALTER TABLE `subasta`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `transaccion_saldo`
--
ALTER TABLE `transaccion_saldo`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `usuario`
--
ALTER TABLE `usuario`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `armas`
--
ALTER TABLE `armas`
  ADD CONSTRAINT `fk_estado_id_a_estado_arma` FOREIGN KEY (`estado_id`) REFERENCES `estado_arma` (`id`);

--
-- Filtros para la tabla `datos_pago`
--
ALTER TABLE `datos_pago`
  ADD CONSTRAINT `fk_datos_pago_pais` FOREIGN KEY (`id_pais`) REFERENCES `pais` (`id`);

--
-- Filtros para la tabla `oferta`
--
ALTER TABLE `oferta`
  ADD CONSTRAINT `fk_oferta_subasta` FOREIGN KEY (`subasta_id`) REFERENCES `subasta` (`id`);

--
-- Filtros para la tabla `subasta`
--
ALTER TABLE `subasta`
  ADD CONSTRAINT `fk_subasta_arma_id` FOREIGN KEY (`arma_id`) REFERENCES `armas` (`id`);

--
-- Filtros para la tabla `usuario`
--
ALTER TABLE `usuario`
  ADD CONSTRAINT `fk_usuarioID_a_subasta_usuario_id` FOREIGN KEY (`id`) REFERENCES `subasta` (`usuario_id`),
  ADD CONSTRAINT `fk_usuario_a_datosPago_usuario_id` FOREIGN KEY (`id`) REFERENCES `datos_pago` (`usuario_id`),
  ADD CONSTRAINT `fk_usuario_a_oferta_usuario_id` FOREIGN KEY (`id`) REFERENCES `oferta` (`usuario_id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;


INSERT INTO estado_arma (id, estado, float_wear)
VALUES 
(1, 'Factory New', 0.07),
(2, 'Minimal Wear', 0.15),
(3, 'Field-Tested', 0.38),
(4, 'Well-Worn', 0.45),
(5, 'Battle-Scarred', 1.0);

INSERT INTO armas (id, id_arma, estado_id, nombre, tipoArma, rareza, rutaImagen)
VALUES
(1, 1, 1, 'AWP-Asiimov', 'Rifles', 'Covert', 'images/Skins CS2/Rifles/AWP/awpasiimov.png');

INSERT INTO armas (id, id_arma, estado_id, nombre, tipoArma, rareza, rutaImagen)
VALUES
(2,2,2,'AK-47-Fire Serpent','Rifles','Covert','images/Skins CS2/Rifles/AK-47/ak47fireSerpent.png');

UPDATE armas
SET rutaImagen='images/Skins CS2/Rifles/AK-47/AK47 fire serpent.png'
WHERE id=2;


INSERT INTO armas (id, id_arma, estado_id, nombre, tipoArma, rareza, rutaImagen)
VALUES
(3,3,3,'M4A4-Howl','Rifles','Covert','images/Skins CS2/Rifles/M4A4/M4A4 howl.png');


INSERT INTO armas (id, id_arma, estado_id, nombre, tipoArma, rareza, rutaImagen)
VALUES
(4,4,4,'Butterfly Knife - Marble Fade','Knives','Covert','images/Skins CS2/Knives/BUTTERFLY/BUTTERFLY marble fade.png');

INSERT INTO armas (id, id_arma, estado_id, nombre, tipoArma, rareza, rutaImagen)
VALUES
(5,5,5,'USP-S - Kill Confirmed','Pistols','Covert','images/Skins CS2/Pistols/USP-S/USP kill confirmed.png');

INSERT INTO armas (id, id_arma, estado_id, nombre, tipoArma, rareza, rutaImagen)
VALUES
(6,6,4,'Bayoneta M9 - Gamma Doppler','Knives','Covert','images/Skins CS2/Knives/M9 BAYONET/M9 gamma doppler.png');

INSERT INTO armas (id, id_arma, estado_id, nombre, tipoArma, rareza, rutaImagen)
VALUES
(7,7,1,'M4A1-S - Knight','Rifles','Classified','images/Skins CS2/Rifles/M4A1-S/M4A1-S knight.png');

INSERT INTO armas (id, id_arma, estado_id, nombre, tipoArma, rareza, rutaImagen)
VALUES
(8,8,1,'MAC-10 Stalker','Rifles','Covert','images/Skins CS2/Submachine Guns/MAC-10/MAC 10 stalker.png');