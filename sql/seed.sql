USE restaurante_x;

INSERT IGNORE INTO categories (id, name, description)
VALUES
    (1, 'Pizzas', 'Pizzas artesanales'),
    (2, 'Bebidas', 'Bebidas frias y calientes'),
    (3, 'Postres', 'Postres caseros');

INSERT IGNORE INTO products (id, category_id, name, description, unit_price, is_active)
VALUES
    (1, 1, 'Pizza Pepperoni', 'Masa artesanal con pepperoni', 8500.00, TRUE),
    (2, 1, 'Pizza Hawaiana', 'Jamon, pina y queso mozzarella', 9000.00, TRUE),
    (3, 2, 'Refresco 600ml', 'Bebida gaseosa', 1200.00, TRUE),
    (4, 3, 'Cheesecake', 'Porcion individual', 2500.00, TRUE);
