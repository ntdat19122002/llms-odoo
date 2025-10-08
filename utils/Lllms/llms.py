import shopify
import json

def makeLlmsTxtContent(store, content_setting):
    store.init_nest_llms_txt_shopify_session()
    lines = []
    graphql = shopify.GraphQL()

    if content_setting.get('allPages'):
        lines.append('allPages=true')

    query_parts = []

    # Products
    if content_setting.get('products', {}).get('status'):
        products_setting = content_setting['products']
        apply_to = products_setting.get('applyTo')
        lines.append(f'products.applyTo={apply_to}')
        if apply_to == 'allProduct':
            query_parts.append('''
                products(first: 250) {
                    edges { node { handle } }
                }
            ''')
        elif apply_to in ['selectedProduct', 'exceptSelectedProduct']:
            product_ids = [f'"gid://shopify/Product/{pid}"' for pid in products_setting.get('applyObject', [])]
            if product_ids:
                query_parts.append(f'''
                    products_by_id: nodes(ids: [{",".join(product_ids)}]) {{
                        ... on Product {{
                            handle
                        }}
                    }}
                ''')

    # Collections
    if content_setting.get('collections', {}).get('status'):
        collections_setting = content_setting['collections']
        apply_to = collections_setting.get('applyTo')
        lines.append(f'collections.applyTo={apply_to}')
        if apply_to == 'allCollection':
            query_parts.append('''
                collections(first: 250) {
                    edges { node { handle } }
                }
            ''')
        elif apply_to in ['selectedCollection', 'exceptSelectedCollection']:
            collection_ids = [f'"{cid}"' for cid in collections_setting.get('applyObject', [])]
            if collection_ids:
                query_parts.append(f'''
                    collections_by_id: nodes(ids: [{",".join(collection_ids)}]) {{
                        ... on Collection {{
                            handle
                        }}
                    }}
                ''')

    # Blogs
    if content_setting.get('blogs', {}).get('status'):
        blogs_setting = content_setting['blogs']
        apply_to = blogs_setting.get('applyTo')
        lines.append(f'blogs.applyTo={apply_to}')
        if apply_to == 'allBlog':
            query_parts.append('''
                blogs(first: 250) {
                    edges { node { handle } }
                }
            ''')
        elif apply_to in ['selectedBlog', 'exceptSelectedBlog']:
            blog_ids = [f'"gid://shopify/Blog/{bid}"' for bid in blogs_setting.get('applyObject', [])]
            if blog_ids:
                query_parts.append(f'''
                    blogs_by_id: nodes(ids: [{",".join(blog_ids)}]) {{
                        ... on Blog {{
                            handle
                        }}
                    }}
                ''')

    if query_parts:
        full_query = f"{{ { ' '.join(query_parts) } }}"
        result = json.loads(graphql.execute(full_query))

        if 'data' in result:
            data = result['data']
            if 'products' in data and data['products']['edges']:
                handles = [edge['node']['handle'] for edge in data['products']['edges']]
                lines.append(f'products.handles={",".join(handles)}')
            if 'products_by_id' in data and data['products_by_id']:
                handles = [node['handle'] for node in data['products_by_id'] if node]
                lines.append(f'products.handles={",".join(handles)}')

            if 'collections' in data and data['collections']['edges']:
                handles = [edge['node']['handle'] for edge in data['collections']['edges']]
                lines.append(f'collections.handles={",".join(handles)}')
            if 'collections_by_id' in data and data['collections_by_id']:
                handles = [node['handle'] for node in data['collections_by_id'] if node]
                lines.append(f'collections.handles={",".join(handles)}')

            if 'blogs' in data and data['blogs']['edges']:
                handles = [edge['node']['handle'] for edge in data['blogs']['edges']]
                lines.append(f'blogs.handles={",".join(handles)}')
            if 'blogs_by_id' in data and data['blogs_by_id']:
                handles = [node['handle'] for node in data['blogs_by_id'] if node]
                lines.append(f'blogs.handles={",".join(handles)}')
    print(lines)

    shopify.ShopifyResource.clear_session()
    return '\n'.join(lines)