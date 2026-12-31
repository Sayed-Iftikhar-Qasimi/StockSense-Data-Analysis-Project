"""Add, update and delete products."""
import storage


class Inventory:
    def __init__(self):
        self.products = storage.load_table(storage.PRODUCTS_FILE,
                                           storage.PRODUCT_COLUMNS)

    def save(self):
        storage.save_table(self.products, storage.PRODUCTS_FILE)

    def add(self, product):
        if not product["id"] or not product["name"]:
            raise ValueError("ID and name are required.")
        if product["id"] in self.products["id"].values:
            raise ValueError("This ID already exists.")
        row = [product[column] for column in storage.PRODUCT_COLUMNS]
        self.products.loc[len(self.products)] = row
        self.save()

    def update(self, product_id, changes):
        match = self.products["id"] == product_id
        for column, value in changes.items():
            self.products.loc[match, column] = value
        self.save()

    def delete(self, product_id):
        keep = self.products["id"] != product_id
        self.products = self.products[keep].reset_index(drop=True)
        self.save()
