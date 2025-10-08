import shopify


def get_main_theme():
    themes_query = '''
                {
                    themes(first:1, roles:MAIN) {
                    edges {
                      node {
                        id
                        role
                      }
                    }
                  }
                }'''
    themes_query_graphql = shopify.GraphQL().execute(query=themes_query)
    return themes_query_graphql


def get_setting_data_json():
    query = '''
    {
      themes(first: 1, roles: MAIN) {
        edges {
          node {
            id
            role
            files(filenames: ["config/settings_data.json"], first: 1) {
              nodes {
                body {
                  ... on OnlineStoreThemeFileBodyText{
                    content
                  }
                }
              }
            }
          }
        }
      }
    }'''
    query_graphql = shopify.GraphQL().execute(query=query)
    return query_graphql
