
CREATE DATABASE IF NOT EXISTS sistema_gestion
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE sistema_gestion;

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS `tipos_producto`;
CREATE TABLE `tipos_producto` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(100) NOT NULL,
  `valor` VARCHAR(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `valor` (`valor`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `tipos_producto` (`id`, `nombre`, `valor`) VALUES
  (1, 'Plato', 'plato'),
  (2, 'Bebida', 'bebida'),
  (3, 'Adicional', 'adicional');

DROP TABLE IF EXISTS `categorias_producto`;
CREATE TABLE `categorias_producto` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(100) NOT NULL,
  `tipo_id` INT NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `nombre` (`nombre`, `tipo_id`),
  KEY `tipo_id` (`tipo_id`),
  CONSTRAINT `categorias_producto_ibfk_1`
    FOREIGN KEY (`tipo_id`) REFERENCES `tipos_producto` (`id`)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `categorias_producto` (`id`, `nombre`, `tipo_id`) VALUES
  (1, 'General', 1),
  (2, 'General', 2),
  (3, 'General', 3);

DROP TABLE IF EXISTS `productos`;
CREATE TABLE `productos` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(100) NOT NULL,
  `tipo_id` INT NOT NULL,
  `categoria_id` INT DEFAULT NULL,
  `precio` DECIMAL(10,2) NOT NULL,
  `activo` TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (`id`),
  KEY `tipo_id` (`tipo_id`),
  KEY `categoria_id` (`categoria_id`),
  CONSTRAINT `productos_ibfk_1`
    FOREIGN KEY (`tipo_id`) REFERENCES `tipos_producto` (`id`)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `productos_ibfk_2`
    FOREIGN KEY (`categoria_id`) REFERENCES `categorias_producto` (`id`)
    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `productos` (`nombre`, `tipo_id`, `categoria_id`, `precio`, `activo`) VALUES
  ('Seco de pollo', 1, 1, 4.50, 1),
  ('Encebollado', 1, 1, 4.00, 1),
  ('Ceviche de camarón', 1, 1, 6.50, 1),
  ('Arroz con menestra y carne', 1, 1, 3.50, 1),
  ('Gaseosa 400ml', 2, 2, 1.25, 1),
  ('Jugo natural', 2, 2, 1.75, 1),
  ('Agua con gas', 2, 2, 1.00, 1),
  ('Patacones', 3, 3, 2.00, 1),
  ('Porción de arroz extra', 3, 3, 1.00, 1);

DROP TABLE IF EXISTS `usuarios`;
CREATE TABLE `usuarios` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `usuario` VARCHAR(50) NOT NULL,
  `nombre_completo` VARCHAR(100) NOT NULL DEFAULT '',
  `password` VARCHAR(255) NOT NULL,
  `rol` ENUM('dueno','mesero','cajero','mesero_cajero','cocina') NOT NULL DEFAULT 'mesero',
  `activo` TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (`id`),
  UNIQUE KEY `usuario` (`usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `usuarios` (`usuario`, `nombre_completo`, `password`, `rol`) VALUES
  ('admin', 'Administrador', 'scrypt:32768:8:1$nsqaXwAyZjbQzHlB$559d42765ae8a85e857c423394f21c87119e6f96068de23fa3e577f1dad7813e907aab98f9e731176381d103d786ec767f734e09a4a6880d5488c5b92befc476', 'dueno'),
  ('mesero1', 'Mesero Uno', 'scrypt:32768:8:1$zhkTPlzNuodi3pav$4444c527f584affc58212f6054534a8dc808d519ad166bb7e2689ae4c5f6b0c307d7998e150e19389f68932198f182746eb5d158ea6c2d3e01390ff43957fde5', 'mesero'),
  ('mesero2', 'Mesero Dos', 'scrypt:32768:8:1$nFOQf5IAFP5V2DvZ$6428a91b624ed9611eed085d31854f49199ef0e081fd91a60851f1f22ef70a63e5365d11303b92f3ef9cc0cf291e64113e72fdf968edcb96abdfc2697b074da1', 'mesero'),
  ('caja1', 'Cajero Uno', 'scrypt:32768:8:1$9t6zALOHtiKJE2Ch$146d8172b9449329f6d59ae35e568bb6f325d6874e79fccd5a8dcd5217d578a711370a7c6d5f394e5e914c3364909a5ca240ae6185f45a4344d6aeaee58c6c15', 'cajero'),
  ('cocina1', 'Cocina Uno', 'scrypt:32768:8:1$g0Zg2BHs0sv1iovV$925f3904b8de6e39aca40d1c70e0ef28cb948bc7f1ad05ebd9db19b3a341b777e49cec5a19b7f6b71f0c3ad1b66736f08b057c0b3d974690642a76f2656ac953', 'cocina');

DROP TABLE IF EXISTS `mesas`;
CREATE TABLE `mesas` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `numero` VARCHAR(20) NOT NULL,
  `estado` ENUM('libre','ocupada','reservada') NOT NULL DEFAULT 'libre',
  PRIMARY KEY (`id`),
  UNIQUE KEY `numero` (`numero`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `mesas` (`numero`, `estado`) VALUES
  ('1', 'libre'), ('2', 'libre'), ('3', 'libre'), ('4', 'libre'),
  ('5', 'libre'), ('6', 'libre'), ('7', 'libre'), ('8', 'libre');

DROP TABLE IF EXISTS `pedidos`;
CREATE TABLE `pedidos` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `fecha` DATE NOT NULL,
  `hora` TIME NOT NULL,
  `usuario_id` INT DEFAULT NULL,
  `mesero` VARCHAR(100) DEFAULT NULL,
  `mesa_id` INT DEFAULT NULL,
  `descripcion` TEXT,
  `forma_pago` VARCHAR(50) DEFAULT NULL,
  `estado` ENUM('en_curso','enviado','en_preparacion','listo','entregado','pagado','cancelado')
            NOT NULL DEFAULT 'en_curso',
  `total` DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  `creado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `actualizado_en` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `usuario_id` (`usuario_id`),
  KEY `mesa_id` (`mesa_id`),
  KEY `idx_estado` (`estado`),
  KEY `idx_fecha` (`fecha`),
  CONSTRAINT `pedidos_ibfk_1`
    FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`)
    ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `pedidos_ibfk_2`
    FOREIGN KEY (`mesa_id`) REFERENCES `mesas` (`id`)
    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `pedido_detalle`;
CREATE TABLE `pedido_detalle` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `pedido_id` INT NOT NULL,
  `producto_id` INT NOT NULL,
  `cantidad` INT NOT NULL,
  `precio_unitario` DECIMAL(10,2) NOT NULL,
  `subtotal` DECIMAL(10,2) NOT NULL,
  `observaciones` VARCHAR(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `pedido_id` (`pedido_id`),
  KEY `producto_id` (`producto_id`),
  CONSTRAINT `pedido_detalle_ibfk_1`
    FOREIGN KEY (`pedido_id`) REFERENCES `pedidos` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `pedido_detalle_ibfk_2`
    FOREIGN KEY (`producto_id`) REFERENCES `productos` (`id`)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `pedido_historial`;
CREATE TABLE `pedido_historial` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `pedido_id` INT NOT NULL,
  `usuario` VARCHAR(100) DEFAULT NULL,
  `fecha` DATETIME NOT NULL,
  `descripcion` TEXT NOT NULL,
  PRIMARY KEY (`id`),
  KEY `pedido_id` (`pedido_id`),
  CONSTRAINT `pedido_historial_ibfk_1`
    FOREIGN KEY (`pedido_id`) REFERENCES `pedidos` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `pedido_pagos`;
CREATE TABLE `pedido_pagos` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `pedido_id` INT NOT NULL,
  `monto` DECIMAL(10,2) NOT NULL,
  `forma_pago` VARCHAR(50) NOT NULL,
  `fecha_pago` DATETIME NOT NULL,
  `comprobante` VARCHAR(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `pedido_id` (`pedido_id`),
  CONSTRAINT `pedido_pagos_ibfk_1`
    FOREIGN KEY (`pedido_id`) REFERENCES `pedidos` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;
