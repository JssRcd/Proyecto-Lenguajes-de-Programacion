using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json.Serialization;

namespace Smart_POS_Back.Models;

[Table("detalle_ventas")]
public class DetalleVenta
{
    [Key]
    [Column("id")]
    public int Id { get; set; }

    [Column("venta_id")]
    public int VentaId { get; set; }
    
    [JsonIgnore]
    [ForeignKey("VentaId")]
    public Venta? Venta { get; set; }

    [Column("producto_id")]
    public int ProductoId { get; set; }
    
    [ForeignKey("ProductoId")]
    public Producto? Producto { get; set; }

    [Column("cantidad")]
    public int Cantidad { get; set; }

    [Column("precio_unitario")]
    public decimal PrecioUnitario { get; set; }

    [Column("subtotal")]
    public decimal Subtotal { get; set; }
}