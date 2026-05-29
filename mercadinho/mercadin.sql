/*CREATE DATABASE mercado;

USE mercado;*/

/*CREATE TABLE cliente (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(80) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    senha VARCHAR(200) NOT NULL
);

CREATE TABLE produto (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    categoria VARCHAR(50) NOT NULL,
    preco FLOAT NOT NULL
);

CREATE TABLE carrinho (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cliente_id INT,
    produto_id INT,
    FOREIGN KEY (cliente_id) REFERENCES cliente(id),
    FOREIGN KEY (produto_id) REFERENCES produto(id)
);

INSERT INTO produto (nome, categoria, preco) VALUES
('Arroz 5kg', 'Alimentos', 25.99),
('Feijão 1kg', 'Alimentos', 10.50),
('Açúcar 1kg', 'Alimentos', 4.99),
('Coca-Cola 2L', 'Bebidas', 8.79),
('Água Mineral 1.5L', 'Bebidas', 2.49),
('Detergente 500ml', 'Limpeza', 3.99),
('Papel Higiênico 4un', 'Limpeza', 5.99),
('Shampoo 300ml', 'Higiene Pessoal', 12.99),
('Condicionador 300ml', 'Higiene Pessoal', 14.99),
('Sabonete 90g', 'Higiene Pessoal', 2.99),
('Leite Integral 1L', 'Laticínios', 3.49),
('Queijo Mussarela 500g', 'Laticínios', 15.99),
('Iogurte Natural 170g', 'Laticínios', 2.99),
('Pão Francês 500g', 'Padaria', 4.99),
('Bolo de Chocolate 500g', 'Padaria', 10.99),
('Biscoito Água e Sal 200g', 'Padaria', 3.99),
('Macarrão Espaguete 500g', 'Massas', 2.99),
('Molho de Tomate 340g', 'Massas', 4.49);

ALTER TABLE cliente ADD COLUMN reset_token VARCHAR(100) NULL;*/

select * from cliente;
