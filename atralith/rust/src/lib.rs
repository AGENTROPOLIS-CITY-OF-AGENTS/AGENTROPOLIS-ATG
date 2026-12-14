#![forbid(unsafe_code)]
//! Pure financial preview. No settlement, credentials, network or authority.
#[derive(Debug, PartialEq, Eq)]
pub enum Error { InvalidAmount, Precision, Overflow, Fee, Budget, Expired, Unsupported }
#[derive(Debug, PartialEq, Eq)]
pub struct Preview { pub principal: u128, pub fee: u128, pub total: u128, pub decimals: u8 }
pub fn atomic(s: &str) -> Result<u128, Error> {
    if s.is_empty() || s.len()>39 || !s.bytes().all(|b| b.is_ascii_digit()) { return Err(Error::InvalidAmount); }
    s.parse().map_err(|_| Error::Overflow)
}
pub fn rescale(n:u128, from:u8, to:u8)->Result<u128,Error>{
    if from>24 || to>24 {return Err(Error::Precision);}
    let factor=10u128.pow(from.abs_diff(to) as u32);
    if to>=from {n.checked_mul(factor).ok_or(Error::Overflow)}
    else if n%factor==0 {Ok(n/factor)} else {Err(Error::Precision)}
}
pub fn preview(kind:&str, amount:u128, decimals:u8, fee:u128, max_fee:u128, budget:u128, now:u64, expiry:u64)->Result<Preview,Error>{
    if !matches!(kind,"PAY"|"SEND"){return Err(Error::Unsupported);}
    if decimals>24{return Err(Error::Precision);}
    if now>=expiry{return Err(Error::Expired);}
    if fee>max_fee{return Err(Error::Fee);}
    let total=amount.checked_add(fee).ok_or(Error::Overflow)?;
    if total>budget{return Err(Error::Budget);}
    Ok(Preview{principal:amount,fee,total,decimals})
}
#[cfg(test)]
mod tests {
use super::*;
#[test] fn nano(){assert_eq!(preview("PAY",1,24,0,0,1,1,2).unwrap().total,1);}
#[test] fn float(){assert_eq!(atomic("0.1"),Err(Error::InvalidAmount));}
#[test] fn overflow(){assert_eq!(preview("PAY",u128::MAX,6,1,1,u128::MAX,1,2),Err(Error::Overflow));}
#[test] fn expiry(){assert_eq!(preview("PAY",1,6,0,0,1,2,2),Err(Error::Expired));}
#[test] fn fee(){assert_eq!(preview("PAY",1,6,2,1,10,1,2),Err(Error::Fee));}
#[test] fn budget(){assert_eq!(preview("SEND",1,6,1,1,1,1,2),Err(Error::Budget));}
#[test] fn exact(){assert_eq!(rescale(1000,9,6),Ok(1));assert_eq!(rescale(1,9,6),Err(Error::Precision));}
#[test] fn unsupported(){assert_eq!(preview("SWAP",1,6,0,0,1,1,2),Err(Error::Unsupported));}
#[test] fn precision(){assert_eq!(rescale(1,25,6),Err(Error::Precision));}
}
