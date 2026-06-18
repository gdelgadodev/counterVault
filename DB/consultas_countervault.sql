-- Active: 1781807740321@@127.0.0.1@3306@countervault

INSERT INTO estado_arma (id, estado, float_wear)
VALUES 
(1, 'Factory New', 0.07),
(2, 'Minimal Wear', 0.15),
(3, 'Field-Tested', 0.38),
(4, 'Well-Worn', 0.45),
(5, 'Battle-Scarred', 1.0);

INSERT INTO armas (id, estado_id, nombre, tipoArma, rareza, rutaImagen)
VALUES
( 1, 1, 'AWP-Asiimov', 'Rifles', 'Covert', 'images/Skins CS2/Rifles/AWP/awpasiimov.png'),
(2, 2, 'AK-47-Fire Serpent', 'Rifles', 'Covert', 'images/Skins CS2/Rifles/AK-47/AK47 fire serpent.png'),
(3, 3, 'M4A4-Howl', 'Rifles', 'Covert', 'images/Skins CS2/Rifles/M4A4/M4A4 howl.png'),
(4, 4, 'Butterfly Knife - Marble Fade', 'Knives', 'Covert', 'images/Skins CS2/Knives/BUTTERFLY/BUTTERFLY marble fade.png'),
(5, 5, 'USP-S - Kill Confirmed', 'Pistols', 'Covert', 'images/Skins CS2/Pistols/USP-S/USP kill confirmed.png'),
(6, 4, 'Bayoneta M9 - Gamma Doppler', 'Knives', 'Covert', 'images/Skins CS2/Knives/M9 BAYONET/M9 gamma doppler.png'),
(7,1,'M4A1-S - Knight','Rifles','Classified','images/Skins CS2/Rifles/M4A1-S/M4A1-S knight.png'),
(8,1,'MAC-10 Stalker','Rifles','Covert','images/Skins CS2/Submachine Guns/MAC-10/MAC 10 stalker.png');
INSERT INTO datos_pago (id, usuario_id, formaDePago, nTarjeta, caducidadTarjeta, cvv, titular, id_pais, cp)
VALUES
(1, 1, 'Visa', 1234567890123456, '2025-12-31', 123, 'Juan Pérez', 1, 'C1000'),
(2, 2, 'MasterCard', 9876543210987654, '2024-11-30', 456, 'María Gómez', 2, 'C2000'),
(3, 3, 'Visa', 1111222233334444, '2026-01-31', 789, 'Carlos Rodríguez', 3, 'C3000'),
(4, 4, 'MasterCard', 5555666677778888, '2025-10-31', 321, 'Ana Martínez', 4, 'C4000'),
(5, 5, 'Visa', 9999000011112222, '2024-09-30', 654, 'Luis Fernández', 5, 'C5000'),
(6, 6, 'MasterCard', 3333444455556666, '2026-02-28', 987, 'Sofía López', 6, 'C6000'),
(7, 7, 'Visa', 7777888899990000, '2025-08-31', 432, 'Miguel Sánchez', 7, 'C7000'),
(8, 8, 'MasterCard', 2222333344445555, '2024-07-31', 765, 'Laura García', 8, 'C8000');

INSERT INTO pais (id, nombre)
VALUES
(1, 'Argentina'),
(2, 'Brasil'),
(3, 'Chile'),
(4, 'Colombia'),
(5, 'México'),
(6, 'Peru'),
(7, 'Venezuela'),
(8, 'Uruguay');

INSERT INTO oferta (id, usuario_id, subasta_id, valor)
VALUES
(1, 1, 1, 46.0),
(2, 2, 2, 900.0),
(3, 3, 3, 12600.0),
(4, 4, 4, 2390.0),
(5, 5, 5, 130.0),
(6, 6, 6, 190.0),
(7, 7, 7, 100.0),
(8, 8, 8, 20.0);

INSERT INTO subasta (id, arma_id, precioMinimo, tiempo, estado, usuario_id)
VALUES
(1, 1, 46.0, '2026-06-30 12:00:00', 'Activa', 1),
(2, 2, 900.0, '2026-07-01 15:00:00', 'Activa', 2),
(3, 3, 12600.0, '2026-07-02 18:00:00', 'Activa', 3),
(4, 4, 2390.0, '2026-07-03 20:00:00', 'Activa', 4),
(5, 5, 130.0, '2026-07-04 10:00:00', 'Activa', 5),
(6, 6, 190.0, '2026-07-05 14:00:00', 'Activa', 6),
(7, 7, 100.0, '2026-07-06 16:00:00', 'Activa', 7),
(8, 8, 20.0, '2026-07-07 19:00:00', 'Activa', 8);

INSERT INTO usuario (id, mail, contraseña, nombreDeUsuario)
VALUES
(1,'juanperez@example.com','password123','JuanPerez'),
(2,'mariagomez@example.com','password456','MariaGomez'),
(3,'carlosrodriguez@example.com','password789','CarlosRodriguez'),
(4,'anamartinez@example.com','password321','AnaMartinez'),
(5,'luisfernandez@example.com','password654','LuisFernandez'),
(6,'sofialopez@example.com','password987','SofiaLopez'),
(7,'miguelsanchez@example.com','password432','MiguelSanchez'),
(8,'lauragarcia@example.com','password765','LauraGarcia');

INSERT INTO transaccion_saldo (id, tipo, valor, usuario_id)
VALUES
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
(16, 'Gastos', 20.0, 8);


SELECT * FROM armas;
SELECT * FROM datos_pago;
SELECT * FROM estado_arma;
SELECT * FROM oferta;
SELECT * FROM pais;
SELECT * FROM subasta;
SELECT * FROM transaccion_saldo;
SELECT * FROM usuario;