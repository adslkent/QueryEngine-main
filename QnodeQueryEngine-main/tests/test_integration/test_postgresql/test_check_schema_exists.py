from databases.vector_db.pgvector_db import PGVectorDB

db = PGVectorDB(min_size=1, max_size=10)

def test_check_schema_exists():
    result = db.check_schema_exists("qbrain_user_2tqdzdhwinukuvsjbx740zdcce3")
    assert result == True

def test_check_schema_exists_false():
    result = db.check_schema_exists("invalid_schema")
    assert result == False