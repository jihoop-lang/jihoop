#ifndef QUOTE_H
#define QUOTE_H

typedef struct Item {
    const char *name;
    int count;
    float price;
} Item;

typedef double (*Discount)(double subtotal);
int valid_name(const char *name);
double quote(const Item *item, Discount apply);

#endif
