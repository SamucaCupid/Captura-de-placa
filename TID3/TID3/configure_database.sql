-- Criação do banco de dados ParkAssistent
CREATE DATABASE IF NOT EXISTS ParkAssistent;

-- Utilização do banco de dados ParkAssistent
USE ParkAssistent;

-- Tabela para armazenar informações das empresas
CREATE TABLE empresa (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome_empresa VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    senha VARCHAR(255) NOT NULL,
    cep VARCHAR(9) NOT NULL,
    endereco VARCHAR(255) NOT NULL,
    bairro VARCHAR(255) NOT NULL,
    cidade VARCHAR(255) NOT NULL,
    vagas INT NOT NULL,
    tipo_preco ENUM('Por hora', 'Diária') NOT NULL,
    preco DECIMAL(10, 2) NOT NULL
);


-- Tabela para armazenar informações dos clientes
CREATE TABLE cliente (
    id INT AUTO_INCREMENT PRIMARY KEY,
    empresa_id INT NOT NULL,
    nome VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    senha VARCHAR(255) NOT NULL,
    placa VARCHAR(7) NOT NULL,

    CONSTRAINT fk_empresa FOREIGN KEY (empresa_id) REFERENCES empresa(id)
    ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE cliente_estacionado (
	id INT AUTO_INCREMENT,
    empresa_id INT NOT NULL,
    cliente_id INT NOT NULL,
    data_chegada DATETIME NOT NULL,
    data_saida DATETIME,
    
    PRIMARY KEY (id),
    CONSTRAINT fk_empresa_id FOREIGN KEY (empresa_id) REFERENCES empresa(id),
    CONSTRAINT fk_cliente_id FOREIGN KEY (cliente_id) REFERENCES cliente(id)
);


CREATE TABLE usuario (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    senha VARCHAR(255) NOT NULL,
    tipo ENUM('Cliente', 'Empresa') NOT NULL
);