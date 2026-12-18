-- Script de criação do banco da Loja Ponto Certo
-- Desenvolvido por Rodrigo Mateus, com auxílio do Professor Possidônio da Firjan/Senai Maracanã.

CREATE DATABASE IF NOT EXISTS loja_ponto_certo
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE loja_ponto_certo;

CREATE TABLE IF NOT EXISTS categorias (
    codigo INT PRIMARY KEY,
    nome VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS produtos (
    codigo INT PRIMARY KEY,
    nome VARCHAR(120) NOT NULL UNIQUE,
    preco DECIMAL(10, 2) NOT NULL,
    quantidade INT NOT NULL DEFAULT 0,
    categoria_codigo INT NOT NULL,
    CONSTRAINT fk_produtos_categoria
        FOREIGN KEY (categoria_codigo)
        REFERENCES categorias (codigo)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT chk_produtos_preco CHECK (preco > 0),
    CONSTRAINT chk_produtos_quantidade CHECK (quantidade >= 0)
);

-- Categorias iniciais usadas durante as aulas
INSERT IGNORE INTO categorias (codigo, nome) VALUES
    (1, 'Papelaria'),
    (2, 'Informática');
