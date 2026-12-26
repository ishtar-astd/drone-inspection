package studio.ilocation.porstgreSQLServer.entities;

import org.apache.ibatis.type.BaseTypeHandler;
import org.apache.ibatis.type.JdbcType;
import org.apache.ibatis.type.TypeHandler;
import org.postgresql.util.PGobject;

import java.sql.CallableStatement;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.Arrays;
import java.util.stream.Collectors;

public class FloatArrayConverter extends BaseTypeHandler<double[][]> {

    @Override
    public void setNonNullParameter(PreparedStatement ps, int i, double[][] parameter, JdbcType jdbcType) throws SQLException {
        PGobject pgArray = new PGobject();
        pgArray.setType("float[]");
        pgArray.setValue(Arrays.stream(parameter)
                .map(array -> Arrays.stream(array).mapToObj(String::valueOf).collect(Collectors.joining(", ", "{", "}")))
                .collect(Collectors.joining(", ", "{", "}")));
        ps.setObject(i, pgArray);
        System.out.println("Array Value: " + pgArray.getValue());
    }

    @Override
    public double[][] getNullableResult(ResultSet rs, String columnName) throws SQLException {
        return getArray(rs.getObject(columnName));
    }

    @Override
    public double[][] getNullableResult(ResultSet rs, int columnIndex) throws SQLException {
        return getArray(rs.getObject(columnIndex));
    }

    @Override
    public double[][] getNullableResult(CallableStatement cs, int columnIndex) throws SQLException {
        return getArray(cs.getObject(columnIndex));
    }

    private double[][] getArray(Object value) {
        if (value == null) {
            return null;
        }
        String[] arrays = value.toString().substring(1, value.toString().length() - 1).split(", \\{");
        double[][] result = new double[arrays.length][];
        for (int i = 0; i < arrays.length; i++) {
            String arrayStr = arrays[i].replaceAll("[\\{\\}]", "").trim();
            result[i] = Arrays.stream(arrayStr.split(", "))
                    .mapToDouble(Double::parseDouble)
                    .toArray();
        }
        return result;
    }
}