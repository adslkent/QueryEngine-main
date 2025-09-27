"""
Qiri.ai. Copyright (c) 2024. All rights reserved.

The QnodeMapper class serves as a database interface layer that maps between Qnode IDs and schema names in the database system. 
"""
from dataclasses import dataclass, field
from databases.vector_db import PGVectorDB

@dataclass
class QnodeMapper:
    db: PGVectorDB = field(default_factory=PGVectorDB)
    
    def get_schema_name(self, qnode_id: str) -> str:
        """
        Converts a Qnode ID to its corresponding schema name by querying the Qnode_Metadata.qnodelist_metadata table.
        Raises a ValueError if the ID doesn't exist.
        """
        query = """
        SELECT schema_name
        FROM "Qnode_Metadata".qnodelist_metadata
        WHERE "api_key"=%(qnode_id)s;"""
        result = self.db.execute(query, {"qnode_id": qnode_id}, True)
        if not result:
            raise ValueError(f"Qnode ID '{qnode_id}' not found")
        return result[0][0]

    
    def get_qnode_unikey(self, schema_name: str) -> str:
        """
        Performs the reverse operation, retrieving the Qnode API key (unikey) associated with a given schema name.
        Raises a ValueError if the schema name isn't found.
        """
        query = """
        SELECT api_key
        FROM "Qnode_Metadata".qnodelist_metadata
        WHERE schema_name=%(schema_name)s;"""
        
        result = self.db.execute(query, {"schema_name": schema_name}, True)
        if not result:
            raise ValueError(f"Schema name '{schema_name}' not found")
        return result[0][0]
    
    def schema_exists(self, schema_name: str) -> bool:
        """
        Checks if a schema exists in the database by querying the information_schema.schemata table.
        """
        query = """
        SELECT EXISTS(
            SELECT 1
            FROM information_schema.schemata
            WHERE schema_name=%(schema_name)s
        );"""
        return self.db.execute(query, {"schema_name": schema_name}, True)[0][0]