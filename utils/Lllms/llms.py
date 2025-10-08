import shopify
import json

def format_price(price_range):
    min_price = price_range['minVariantPrice']
    max_price = price_range['maxVariantPrice']
    if min_price['amount'] == max_price['amount']:
        return f"{min_price['currencyCode']} {float(min_price['amount']):.2f}"
    else:
        return f"{min_price['currencyCode']} {float(min_price['amount']):.2f}-{max_price['currencyCode']} {float(max_price['amount']):.2f}"

def makeLlmsTxtContent(store, content_setting):
    store.init_nest_llms_txt_shopify_session()
    graphql = shopify.GraphQL()

    query_parts = ['''
        shop {
            name
            url
        }
    ''']

    # Products
    if content_setting.get('products', {}).get('status'):
        products_setting = content_setting['products']
        apply_to = products_setting.get('applyTo')
        product_fields = '''
            title
            handle
            priceRangeV2 {
                minVariantPrice { amount currencyCode }
                maxVariantPrice { amount currencyCode }
            }
        '''
        if apply_to == 'allProduct':
            query_parts.append(f'''
                products(first: 250) {{
                    edges {{ node {{ {product_fields} }} }}
                }}
            ''')
        elif apply_to in ['selectedProduct', 'exceptSelectedProduct']:
            product_ids = [f'"gid://shopify/Product/{pid}"' for pid in products_setting.get('applyObject', [])]
            if product_ids:
                query_parts.append(f'''
                    products_by_id: nodes(ids: [{",".join(product_ids)}]) {{
                        ... on Product {{ {product_fields} }}
                    }}
                ''')

    # Collections
    if content_setting.get('collections', {}).get('status'):
        collections_setting = content_setting['collections']
        apply_to = collections_setting.get('applyTo')
        collection_fields = '''
            title
            handle
        '''
        if apply_to == 'allCollection':
            query_parts.append(f'''
                collections(first: 250) {{
                    edges {{ node {{ {collection_fields} }} }}
                }}
            ''')
        elif apply_to in ['selectedCollection', 'exceptSelectedCollection']:
            collection_ids = [f'"{cid}"' for cid in collections_setting.get('applyObject', [])]
            if collection_ids:
                query_parts.append(f'''
                    collections_by_id: nodes(ids: [{",".join(collection_ids)}]) {{
                        ... on Collection {{ {collection_fields} }}
                    }}
                ''')

    # Pages (from allPages flag)
    if content_setting.get('allPages'):
        query_parts.append('''
            pages(first: 250) {
                edges { node { title handle } }
            }
        ''')

    full_query = f"{{ { ' '.join(query_parts) } }}"
    result = json.loads(graphql.execute(full_query))
    lines = []

    if 'data' in result:
        data = result['data']
        shop_info = data.get('shop', {})
        shop_name = shop_info.get('name', '')
        shop_url = shop_info.get('url', '')
        lines.append(f'# [{shop_name}]({shop_url})\n')

        # Process Products
        product_list = []
        if 'products' in data and data['products']['edges']:
            product_list.extend([edge['node'] for edge in data['products']['edges']])
        if 'products_by_id' in data and data['products_by_id']:
            product_list.extend([node for node in data['products_by_id'] if node])
        
        if product_list:
            lines.append('## Products\n')
            for p in product_list:
                price = format_price(p['priceRangeV2'])
                lines.append(f"- [{p['title']}]({shop_url}/products/{p['handle']}) Price: {price}")
            lines.append('\n')

        # Process Collections
        collection_list = []
        if 'collections' in data and data['collections']['edges']:
            collection_list.extend([edge['node'] for edge in data['collections']['edges']])
        if 'collections_by_id' in data and data['collections_by_id']:
            collection_list.extend([node for node in data['collections_by_id'] if node])

        if collection_list:
            lines.append('## Collections\n')
            for c in collection_list:
                lines.append(f"- [{c['title']}]({shop_url}/collections/{c['handle']})")
            lines.append('\n')

        # Process Pages
        if 'pages' in data and data['pages']['edges']:
            lines.append('## Pages\n')
            for page in data['pages']['edges']:
                p = page['node']
                lines.append(f"- [{p['title']}]({shop_url}/pages/{p['handle']})")
            lines.append('\n')

    shopify.ShopifyResource.clear_session()
    return '\n'.join(lines)