-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Jun 18, 2026 at 12:09 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `countervault`
--

-- --------------------------------------------------------

--
-- Table structure for table `armas`
--

CREATE TABLE `armas` (
  `id` int(11) NOT NULL,
  `estado_id` int(11) NOT NULL,
  `nombre` varchar(300) NOT NULL,
  `tipoArma` enum('Rifles','Knives','Gloves','Submachine Guns','Pistols','Agents','Shotguns','Machine Guns') NOT NULL,
  `rareza` enum('Contraband','Covert','Classified','Restricted','Mil-Spec','Industrial-Grade','Consumer-Grade') NOT NULL,
  `rutaImagen` varchar(300) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `armas`
--

INSERT INTO `armas` (`id`, `estado_id`, `nombre`, `tipoArma`, `rareza`, `rutaImagen`) VALUES
(1, 1, 'AWP-Asiimov', 'Rifles', 'Covert', 'images/Skins CS2/Rifles/AWP/awpasiimov.png'),
(2, 2, 'AK-47-Fire Serpent', 'Rifles', 'Covert', 'images/Skins CS2/Rifles/AK-47/AK47 fire serpent.png'),
(3, 3, 'M4A4-Howl', 'Rifles', 'Covert', 'images/Skins CS2/Rifles/M4A4/M4A4 howl.png'),
(4, 4, 'Butterfly Knife - Marble Fade', 'Knives', 'Covert', 'images/Skins CS2/Knives/BUTTERFLY/BUTTERFLY marble fade.png'),
(5, 5, 'USP-S - Kill Confirmed', 'Pistols', 'Covert', 'images/Skins CS2/Pistols/USP-S/USP kill confirmed.png'),
(6, 4, 'Bayoneta M9 - Gamma Doppler', 'Knives', 'Covert', 'images/Skins CS2/Knives/M9 BAYONET/M9 gamma doppler.png'),
(7, 1, 'M4A1-S - Knight', 'Rifles', 'Classified', 'images/Skins CS2/Rifles/M4A1-S/M4A1-S knight.png'),
(8, 1, 'MAC-10 Stalker', 'Rifles', 'Covert', 'images/Skins CS2/Submachine Guns/MAC-10/MAC 10 stalker.png');

-- --------------------------------------------------------

--
-- Table structure for table `datos_pago`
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

--
-- Dumping data for table `datos_pago`
--

INSERT INTO `datos_pago` (`id`, `usuario_id`, `formaDePago`, `nTarjeta`, `caducidadTarjeta`, `cvv`, `titular`, `id_pais`, `cp`) VALUES
(1, 1, 'Visa', 2147483647, '2025-12-31', 123, 'Juan Pérez', 1, 'C1000'),
(2, 2, 'MasterCard', 2147483647, '2024-11-30', 456, 'María Gómez', 2, 'C2000'),
(3, 3, 'Visa', 2147483647, '2026-01-31', 789, 'Carlos Rodríguez', 3, 'C3000'),
(4, 4, 'MasterCard', 2147483647, '2025-10-31', 321, 'Ana Martínez', 4, 'C4000'),
(5, 5, 'Visa', 2147483647, '2024-09-30', 654, 'Luis Fernández', 5, 'C5000'),
(6, 6, 'MasterCard', 2147483647, '2026-02-28', 987, 'Sofía López', 6, 'C6000'),
(7, 7, 'Visa', 2147483647, '2025-08-31', 432, 'Miguel Sánchez', 7, 'C7000'),
(8, 8, 'MasterCard', 2147483647, '2024-07-31', 765, 'Laura García', 8, 'C8000');

-- --------------------------------------------------------

--
-- Table structure for table `estado_arma`
--

CREATE TABLE `estado_arma` (
  `id` int(11) NOT NULL,
  `estado` varchar(300) NOT NULL,
  `float_wear` float NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `estado_arma`
--

INSERT INTO `estado_arma` (`id`, `estado`, `float_wear`) VALUES
(1, 'Factory New', 0.07),
(2, 'Minimal Wear', 0.15),
(3, 'Field-Tested', 0.38),
(4, 'Well-Worn', 0.45),
(5, 'Battle-Scarred', 1);

-- --------------------------------------------------------

--
-- Table structure for table `oferta`
--

CREATE TABLE `oferta` (
  `id` int(11) NOT NULL,
  `usuario_id` int(11) DEFAULT NULL,
  `subasta_id` int(11) NOT NULL,
  `valor` float NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `oferta`
--

INSERT INTO `oferta` (`id`, `usuario_id`, `subasta_id`, `valor`) VALUES
(1, 1, 1, 46),
(2, 2, 2, 900),
(3, 3, 3, 12600),
(4, 4, 4, 2390),
(5, 5, 5, 130),
(6, 6, 6, 190),
(7, 7, 7, 100),
(8, 8, 8, 20);

-- --------------------------------------------------------

--
-- Table structure for table `pais`
--

CREATE TABLE `pais` (
  `id` int(11) NOT NULL,
  `nombre` varchar(300) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `pais`
--

INSERT INTO `pais` (`id`, `nombre`) VALUES
(1, 'Argentina'),
(2, 'Brasil'),
(3, 'Chile'),
(4, 'Colombia'),
(5, 'México'),
(6, 'Peru'),
(7, 'Venezuela'),
(8, 'Uruguay');

-- --------------------------------------------------------

--
-- Table structure for table `subasta`
--

CREATE TABLE `subasta` (
  `id` int(11) NOT NULL,
  `arma_id` int(11) NOT NULL,
  `precioMinimo` float NOT NULL,
  `tiempo` datetime NOT NULL,
  `estado` enum('Activa','Finalizada','Cancelada') NOT NULL,
  `usuario_id` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `subasta`
--

INSERT INTO `subasta` (`id`, `arma_id`, `precioMinimo`, `tiempo`, `estado`, `usuario_id`) VALUES
(1, 1, 46, '2026-06-30 12:00:00', 'Activa', 1),
(2, 2, 900, '2026-07-01 15:00:00', 'Activa', 2),
(3, 3, 12600, '2026-07-02 18:00:00', 'Activa', 3),
(4, 4, 2390, '2026-07-03 20:00:00', 'Activa', 4),
(5, 5, 130, '2026-07-04 10:00:00', 'Activa', 5),
(6, 6, 190, '2026-07-05 14:00:00', 'Activa', 6),
(7, 7, 100, '2026-07-06 16:00:00', 'Activa', 7),
(8, 8, 20, '2026-07-07 19:00:00', 'Activa', 8);

-- --------------------------------------------------------

--
-- Table structure for table `transaccion_saldo`
--

CREATE TABLE `transaccion_saldo` (
  `id` int(11) NOT NULL,
  `tipo` enum('Ingreso','Gastos') NOT NULL,
  `valor` float NOT NULL,
  `usuario_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `transaccion_saldo`
--

INSERT INTO `transaccion_saldo` (`id`, `tipo`, `valor`, `usuario_id`) VALUES
(1, 'Ingreso', 1000, 1),
(2, 'Gastos', 46, 1),
(3, 'Ingreso', 2000, 2),
(4, 'Gastos', 900, 2),
(5, 'Ingreso', 5000, 3),
(6, 'Gastos', 12600, 3),
(7, 'Ingreso', 3000, 4),
(8, 'Gastos', 2390, 4),
(9, 'Ingreso', 1500, 5),
(10, 'Gastos', 130, 5),
(11, 'Ingreso', 2500, 6),
(12, 'Gastos', 190, 6),
(13, 'Ingreso', 1200, 7),
(14, 'Gastos', 100, 7),
(15, 'Ingreso', 800, 8),
(16, 'Gastos', 20, 8);

-- --------------------------------------------------------

--
-- Table structure for table `usuario`
--

CREATE TABLE `usuario` (
  `id` int(11) NOT NULL,
  `mail` varchar(300) NOT NULL,
  `contraseña` varchar(300) NOT NULL,
  `nombreDeUsuario` varchar(300) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `usuario`
--

INSERT INTO `usuario` (`id`, `mail`, `contraseña`, `nombreDeUsuario`) VALUES
(1, 'juanperez@example.com', 'password123', 'JuanPerez'),
(2, 'mariagomez@example.com', 'password456', 'MariaGomez'),
(3, 'carlosrodriguez@example.com', 'password789', 'CarlosRodriguez'),
(4, 'anamartinez@example.com', 'password321', 'AnaMartinez'),
(5, 'luisfernandez@example.com', 'password654', 'LuisFernandez'),
(6, 'sofialopez@example.com', 'password987', 'SofiaLopez'),
(7, 'miguelsanchez@example.com', 'password432', 'MiguelSanchez'),
(8, 'lauragarcia@example.com', 'password765', 'LauraGarcia');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `armas`
--
ALTER TABLE `armas`
  ADD PRIMARY KEY (`id`),
  ADD KEY `estado_id` (`estado_id`);

--
-- Indexes for table `datos_pago`
--
ALTER TABLE `datos_pago`
  ADD PRIMARY KEY (`id`),
  ADD KEY `usuario_id` (`usuario_id`),
  ADD KEY `id_pais` (`id_pais`);

--
-- Indexes for table `estado_arma`
--
ALTER TABLE `estado_arma`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `oferta`
--
ALTER TABLE `oferta`
  ADD PRIMARY KEY (`id`),
  ADD KEY `usuario_id` (`usuario_id`),
  ADD KEY `subasta_id` (`subasta_id`);

--
-- Indexes for table `pais`
--
ALTER TABLE `pais`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `subasta`
--
ALTER TABLE `subasta`
  ADD PRIMARY KEY (`id`),
  ADD KEY `arma_id` (`arma_id`),
  ADD KEY `usuario_id` (`usuario_id`),
  ADD KEY `arma_id_2` (`arma_id`);

--
-- Indexes for table `transaccion_saldo`
--
ALTER TABLE `transaccion_saldo`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_usuario_id_a_usuario.id` (`usuario_id`);

--
-- Indexes for table `usuario`
--
ALTER TABLE `usuario`
  ADD PRIMARY KEY (`id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `armas`
--
ALTER TABLE `armas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=89;

--
-- AUTO_INCREMENT for table `datos_pago`
--
ALTER TABLE `datos_pago`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT for table `estado_arma`
--
ALTER TABLE `estado_arma`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `oferta`
--
ALTER TABLE `oferta`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT for table `pais`
--
ALTER TABLE `pais`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT for table `subasta`
--
ALTER TABLE `subasta`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT for table `transaccion_saldo`
--
ALTER TABLE `transaccion_saldo`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT for table `usuario`
--
ALTER TABLE `usuario`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `armas`
--
ALTER TABLE `armas`
  ADD CONSTRAINT `fk_estado_id_a_estado_arma` FOREIGN KEY (`estado_id`) REFERENCES `estado_arma` (`id`);

--
-- Constraints for table `pais`
--
ALTER TABLE `pais`
  ADD CONSTRAINT `pais_id a pago_pais_id` FOREIGN KEY (`id`) REFERENCES `datos_pago` (`id_pais`);

--
-- Constraints for table `subasta`
--
ALTER TABLE `subasta`
  ADD CONSTRAINT `fk_subasta_arma_id` FOREIGN KEY (`arma_id`) REFERENCES `armas` (`id`),
  ADD CONSTRAINT `id_subasta_a_oferta_subasta` FOREIGN KEY (`id`) REFERENCES `oferta` (`subasta_id`);

--
-- Constraints for table `transaccion_saldo`
--
ALTER TABLE `transaccion_saldo`
  ADD CONSTRAINT `fk_usuario_id_a_usuario.id` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`id`);

--
-- Constraints for table `usuario`
--
ALTER TABLE `usuario`
  ADD CONSTRAINT `fk_usuarioID_a_subasta_usuario_id` FOREIGN KEY (`id`) REFERENCES `subasta` (`usuario_id`),
  ADD CONSTRAINT `fk_usuario_a_datosPago_usuario_id` FOREIGN KEY (`id`) REFERENCES `datos_pago` (`usuario_id`),
  ADD CONSTRAINT `fk_usuario_a_oferta_usuario_id` FOREIGN KEY (`id`) REFERENCES `oferta` (`usuario_id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
